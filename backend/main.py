from datetime import date
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models
import schemas
from database import motor, obter_bd, Base
from auth import (
    verificar_senha,
    gerar_hash_senha,
    criar_token_acesso,
    obter_usuario_atual,
    obter_admin_atual,
)

Base.metadata.create_all(bind=motor)

app = FastAPI(
    title="Sistema de Doação de Sangue",
    description=(
        "API para gestão de doadores, agendamento de doações e controle de "
        "estoque de um hemocentro."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Ao iniciar a API, cria o estoque inicial e a conta de administrador,
# caso ainda não existam no banco.
@app.on_event("startup")
def criar_dados_iniciais():
    bd = next(obter_bd())
    try:
        if not bd.query(models.ItemEstoque).first():
            for tipo in models.TipoSanguineo:
                bd.add(
                    models.ItemEstoque(
                        tipo_sanguineo=tipo, unidades_disponiveis=20, minimo=10
                    )
                )
        if not bd.query(models.Usuario).filter(
            models.Usuario.perfil == models.PerfilUsuario.ADMIN
        ).first():
            admin = models.Usuario(
                nome_completo="Admin - Hemocentro Rio",
                email="admin@hemocentro.com",
                senha_hash=gerar_hash_senha("admin123"),
                perfil=models.PerfilUsuario.ADMIN,
            )
            bd.add(admin)
        bd.commit()
    finally:
        bd.close()


@app.get("/")
def raiz():
    return {"situacao": "ok", "mensagem": "API do Sistema de Doação de Sangue no ar"}


# Rotas de login e cadastro
@app.post("/auth/cadastro", response_model=schemas.UsuarioSaida, tags=["Autenticação"])
def cadastrar(dados: schemas.UsuarioCadastro, bd: Session = Depends(obter_bd)):
    if bd.query(models.Usuario).filter(models.Usuario.email == dados.email).first():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    novo_usuario = models.Usuario(
        nome_completo=dados.nome_completo,
        email=dados.email,
        senha_hash=gerar_hash_senha(dados.senha),
        telefone=dados.telefone,
        tipo_sanguineo=dados.tipo_sanguineo,
    )
    bd.add(novo_usuario)
    bd.commit()
    bd.refresh(novo_usuario)
    return novo_usuario


@app.post("/auth/login", response_model=schemas.Token, tags=["Autenticação"])
def entrar(formulario: OAuth2PasswordRequestForm = Depends(), bd: Session = Depends(obter_bd)):
    usuario = bd.query(models.Usuario).filter(models.Usuario.email == formulario.username).first()
    if not usuario or not verificar_senha(formulario.password, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")
    token = criar_token_acesso({"sub": usuario.email, "perfil": usuario.perfil.value})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/auth/perfil", response_model=schemas.UsuarioSaida, tags=["Autenticação"])
def ver_perfil(usuario_atual: models.Usuario = Depends(obter_usuario_atual)):
    return usuario_atual


# Rotas de agendamento de doações
@app.post("/agendamentos", response_model=schemas.AgendamentoSaida, tags=["Agendamentos"])
def criar_agendamento(
    dados: schemas.AgendamentoCadastro,
    usuario_atual: models.Usuario = Depends(obter_usuario_atual),
    bd: Session = Depends(obter_bd),
):
    novo_agendamento = models.Agendamento(
        doador_id=usuario_atual.id,
        data_hora=dados.data_hora,
        local=dados.local,
        observacoes=dados.observacoes,
    )
    bd.add(novo_agendamento)
    bd.commit()
    bd.refresh(novo_agendamento)
    return novo_agendamento


@app.get("/agendamentos/meus", response_model=List[schemas.AgendamentoSaida], tags=["Agendamentos"])
def meus_agendamentos(
    usuario_atual: models.Usuario = Depends(obter_usuario_atual), bd: Session = Depends(obter_bd)
):
    return (
        bd.query(models.Agendamento)
        .filter(models.Agendamento.doador_id == usuario_atual.id)
        .order_by(models.Agendamento.data_hora.desc())
        .all()
    )


@app.get("/agendamentos", response_model=List[schemas.AgendamentoSaida], tags=["Agendamentos"])
def listar_agendamentos(
    filtro_status: Optional[models.StatusAgendamento] = None,
    admin: models.Usuario = Depends(obter_admin_atual),
    bd: Session = Depends(obter_bd),
):
    consulta = bd.query(models.Agendamento)
    if filtro_status:
        consulta = consulta.filter(models.Agendamento.status == filtro_status)
    return consulta.order_by(models.Agendamento.data_hora).all()


@app.patch(
    "/agendamentos/{agendamento_id}/status",
    response_model=schemas.AgendamentoSaida,
    tags=["Agendamentos"],
)
def atualizar_status_agendamento(
    agendamento_id: int,
    dados: schemas.AtualizacaoStatus,
    admin: models.Usuario = Depends(obter_admin_atual),
    bd: Session = Depends(obter_bd),
):
    agendamento = bd.query(models.Agendamento).filter(models.Agendamento.id == agendamento_id).first()
    if not agendamento:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")

    agendamento.status = dados.status

    # Doação concluída: registra a data da última doação do doador
    # e soma 1 unidade ao estoque do tipo sanguíneo dele.
    if dados.status == models.StatusAgendamento.CONCLUIDO:
        doador = bd.query(models.Usuario).filter(models.Usuario.id == agendamento.doador_id).first()
        if doador:
            doador.data_ultima_doacao = date.today()
            if doador.tipo_sanguineo:
                item = (
                    bd.query(models.ItemEstoque)
                    .filter(models.ItemEstoque.tipo_sanguineo == doador.tipo_sanguineo)
                    .first()
                )
                if item:
                    item.unidades_disponiveis += 1

    bd.commit()
    bd.refresh(agendamento)
    return agendamento


# Rotas do estoque de sangue
@app.get("/estoque", response_model=List[schemas.EstoqueSaida], tags=["Estoque"])
def ver_estoque(bd: Session = Depends(obter_bd)):
    return bd.query(models.ItemEstoque).all()


@app.get("/estoque/baixo", response_model=List[schemas.EstoqueSaida], tags=["Estoque"])
def estoque_baixo(admin: models.Usuario = Depends(obter_admin_atual), bd: Session = Depends(obter_bd)):
    itens = bd.query(models.ItemEstoque).all()
    return [i for i in itens if i.unidades_disponiveis < i.minimo]


@app.patch("/estoque/{tipo_sanguineo}", response_model=schemas.EstoqueSaida, tags=["Estoque"])
def atualizar_estoque(
    tipo_sanguineo: models.TipoSanguineo,
    dados: schemas.EstoqueAtualizacao,
    admin: models.Usuario = Depends(obter_admin_atual),
    bd: Session = Depends(obter_bd),
):
    item = (
        bd.query(models.ItemEstoque)
        .filter(models.ItemEstoque.tipo_sanguineo == tipo_sanguineo)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Tipo sanguíneo não encontrado")
    item.unidades_disponiveis = dados.unidades_disponiveis
    bd.commit()
    bd.refresh(item)
    return item

from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import obter_bd
import models

# Em um sistema real, esta chave ficaria em uma variável de ambiente.
CHAVE_SECRETA = "chave-secreta-do-projeto-doacerto"
ALGORITMO = "HS256"
MINUTOS_EXPIRACAO_TOKEN = 60 * 8  # 8 horas

contexto_senha = CryptContext(schemes=["bcrypt"], deprecated="auto")
esquema_oauth2 = OAuth2PasswordBearer(tokenUrl="auth/login")


def verificar_senha(senha_digitada: str, senha_hash: str) -> bool:
    return contexto_senha.verify(senha_digitada, senha_hash)


def gerar_hash_senha(senha: str) -> str:
    return contexto_senha.hash(senha)


def criar_token_acesso(dados: dict, validade: Optional[timedelta] = None) -> str:
    conteudo = dados.copy()
    expiracao = datetime.utcnow() + (validade or timedelta(minutes=MINUTOS_EXPIRACAO_TOKEN))
    conteudo.update({"exp": expiracao})
    return jwt.encode(conteudo, CHAVE_SECRETA, algorithm=ALGORITMO)


def obter_usuario_atual(
    token: str = Depends(esquema_oauth2), bd: Session = Depends(obter_bd)
) -> models.Usuario:
    erro_credenciais = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        conteudo = jwt.decode(token, CHAVE_SECRETA, algorithms=[ALGORITMO])
        email: str = conteudo.get("sub")
        if email is None:
            raise erro_credenciais
    except JWTError:
        raise erro_credenciais

    usuario = bd.query(models.Usuario).filter(models.Usuario.email == email).first()
    if usuario is None:
        raise erro_credenciais
    return usuario


def obter_admin_atual(usuario: models.Usuario = Depends(obter_usuario_atual)) -> models.Usuario:
    if usuario.perfil != models.PerfilUsuario.ADMIN:
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return usuario

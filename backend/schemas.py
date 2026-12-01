from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from models import TipoSanguineo, PerfilUsuario, StatusAgendamento


class UsuarioCadastro(BaseModel):
    nome_completo: str
    email: EmailStr
    senha: str
    telefone: Optional[str] = None
    tipo_sanguineo: Optional[TipoSanguineo] = None


class UsuarioSaida(BaseModel):
    id: int
    nome_completo: str
    email: EmailStr
    telefone: Optional[str] = None
    tipo_sanguineo: Optional[TipoSanguineo] = None
    perfil: PerfilUsuario
    data_ultima_doacao: Optional[date] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    # Os nomes access_token e token_type seguem o padrão OAuth2 usado pelo FastAPI.
    access_token: str
    token_type: str


class AgendamentoCadastro(BaseModel):
    data_hora: datetime
    local: str
    observacoes: Optional[str] = None


class AgendamentoSaida(BaseModel):
    id: int
    doador_id: int
    data_hora: datetime
    local: str
    status: StatusAgendamento
    observacoes: Optional[str] = None

    class Config:
        from_attributes = True


class AtualizacaoStatus(BaseModel):
    status: StatusAgendamento


class EstoqueSaida(BaseModel):
    tipo_sanguineo: TipoSanguineo
    unidades_disponiveis: int
    minimo: int

    class Config:
        from_attributes = True


class EstoqueAtualizacao(BaseModel):
    unidades_disponiveis: int

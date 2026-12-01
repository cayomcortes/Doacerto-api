import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship

from database import Base


class TipoSanguineo(str, enum.Enum):
    A_POSITIVO = "A+"
    A_NEGATIVO = "A-"
    B_POSITIVO = "B+"
    B_NEGATIVO = "B-"
    AB_POSITIVO = "AB+"
    AB_NEGATIVO = "AB-"
    O_POSITIVO = "O+"
    O_NEGATIVO = "O-"


class PerfilUsuario(str, enum.Enum):
    DOADOR = "doador"
    ADMIN = "admin"


class StatusAgendamento(str, enum.Enum):
    AGENDADO = "agendado"
    CONCLUIDO = "concluido"
    CANCELADO = "cancelado"


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome_completo = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    senha_hash = Column(String, nullable=False)
    tipo_sanguineo = Column(Enum(TipoSanguineo), nullable=True)
    perfil = Column(Enum(PerfilUsuario), default=PerfilUsuario.DOADOR)
    telefone = Column(String, nullable=True)
    data_ultima_doacao = Column(Date, nullable=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    agendamentos = relationship("Agendamento", back_populates="doador")


class Agendamento(Base):
    __tablename__ = "agendamentos"

    id = Column(Integer, primary_key=True, index=True)
    doador_id = Column(Integer, ForeignKey("usuarios.id"))
    data_hora = Column(DateTime, nullable=False)
    local = Column(String, nullable=False)
    status = Column(Enum(StatusAgendamento), default=StatusAgendamento.AGENDADO)
    observacoes = Column(String, nullable=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    doador = relationship("Usuario", back_populates="agendamentos")


class ItemEstoque(Base):
    __tablename__ = "estoque"

    id = Column(Integer, primary_key=True, index=True)
    tipo_sanguineo = Column(Enum(TipoSanguineo), unique=True, nullable=False)
    unidades_disponiveis = Column(Integer, default=0)
    minimo = Column(Integer, default=10)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

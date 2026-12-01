from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

URL_BANCO_DE_DADOS = "sqlite:///./doacao_sangue.db"

motor = create_engine(
    URL_BANCO_DE_DADOS, connect_args={"check_same_thread": False}
)
SessaoLocal = sessionmaker(autocommit=False, autoflush=False, bind=motor)

Base = declarative_base()


def obter_bd():
    bd = SessaoLocal()
    try:
        yield bd
    finally:
        bd.close()

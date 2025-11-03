# src/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus
import os

# 🔧 Dados de conexão — você pode mudar aqui ou usar variáveis de ambiente
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", "cs0707"))  # <-- codifica caracteres especiais
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "altus_db")

SQLALCHEMY_DATABASE_URL = (
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Cria o mecanismo de conexão
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"options": "-c client_encoding=utf8"}
)


# Cria a sessão (usada para interagir com o banco)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#  Base para os modelos (tabelas)
Base = declarative_base()

# Teste de conexão
if __name__ == "__main__":
    try:
        with engine.connect() as conn:
            print("✅ Conexão com PostgreSQL estabelecida com sucesso!")
    except Exception as e:
        print("❌ Erro ao conectar ao banco:", e)

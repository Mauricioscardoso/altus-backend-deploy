from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus
from dotenv import load_dotenv
import os

# 🔹 Carrega variáveis do arquivo .env
load_dotenv()

# 🔧 Dados de conexão via variáveis de ambiente
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD"))  # codifica caracteres especiais
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

SQLALCHEMY_DATABASE_URL = (
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Cria o mecanismo de conexão
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"options": "-c client_encoding=utf8"}
)

# Sessão e base
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Teste rápido (opcional)
if __name__ == "__main__":
    try:
        with engine.connect() as conn:
            print("✅ Conexão com PostgreSQL estabelecida com sucesso!")
    except Exception as e:
        print("❌ Erro ao conectar ao banco:", e)
# Sessão de banco de dados (usada nas rotas)
from sqlalchemy.orm import sessionmaker

# (já deve ter acima algo como engine = create_engine(...))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

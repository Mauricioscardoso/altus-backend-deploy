import sys
import os
from sqlalchemy import text

# garante que o caminho src/ seja reconhecido
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.database import Base, engine
from src.models.user_model import User
from src.models.job_model import Job
from src.models.candidate_model import Candidate
from src.models.score_model import Score

def reset_database():
    print("🔄 Reiniciando banco de dados...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✅ Banco recriado com sucesso!")

def test_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print(" Conexão com o banco de dados OK:", result.scalar())
    except Exception as e:
        print(" Erro ao conectar no banco:", e)

if __name__ == "__main__":
    test_connection()
    reset_database()

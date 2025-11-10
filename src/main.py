import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# adiciona o diretório raiz do projeto ao PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Imports principais
from src.database import Base, engine
from src.models.user_model import User
from src.models.candidate_model import Candidate
from src.models.job_model import Job
from src.models.score_model import Score

# 🔹 IMPORTES NOVOS
from src.routes.user_routes import router as user_router
from src.routes.job_routes import router as job_router          # novo
from src.routes.candidate_routes import router as candidate_router  # novo

# Cria as tabelas no banco (caso ainda não existam)
Base.metadata.create_all(bind=engine)

# Inicializa o app FastAPI
app = FastAPI(
    title="Altus Recruitment API",
    description="API para gestão de vagas, candidatos e pontuação técnica",
    version="1.0.0"
)

# Configura o CORS (para permitir acessos externos — ex: frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # em produção, substitua pelo domínio do frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔹 Registro das rotas
app.include_router(user_router)
app.include_router(job_router)
app.include_router(candidate_router)

# Rota inicial simples (teste)
@app.get("/")
def home():
    return {"status": "online", "message": "API Altus funcionando!"}

# Execução local
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)

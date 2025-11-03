
#  Projeto Altus Backend

Backend desenvolvido em **FastAPI + PostgreSQL + SQLAlchemy**, com rotas REST para gerenciamento de usuários, candidatos e vagas.

---

##  Estrutura do projeto

src/
├── main.py # ponto de entrada do FastAPI
├── database.py # conexão com o PostgreSQL
├── init_db.py # script para criar as tabelas
├── models/ # modelos SQLAlchemy
├── routes/ # rotas da API
└── schemas/ # validação Pydantic


---

##  Configuração local

### 1️ Clonar o projeto

```bash
git clone https://github.com/pablomrx/ProjetoAltus-BackEnd
cd altus-backend

## Criar Ambiente Virtual

python -m venv .venv
.\.venv\Scripts\activate


## Criar o ambiente virtual

python -m venv .venv
.\.venv\Scripts\activate


## Instalar Dependências

pip install -r requirements.txt

## Criar o arquivo .env na raiz

DATABASE_URL=postgresql+psycopg2://postgres:SENHA@localhost:5432/altus_db

## Criar Tabelas

python src/init_db.py


## Rodar API

uvicorn src.main:app --reload

# Abra no navegador:
 
🌍 http://127.0.0.1:8000
 → status da API

📘 http://127.0.0.1:8000/docs
 → Swagger com os endpoints

## Requisitos

Python 3.10+
PostgreSQL 14+
FastAPI, SQLAlchemy, psycopg2, Pydantic
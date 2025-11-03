from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import engine, Base
from src.models.user_model import User
from pydantic import BaseModel
from sqlalchemy import select
from src.database import engine
from sqlalchemy.orm import sessionmaker

# Cria o router do FastAPI
router = APIRouter(prefix="/users", tags=["Users"])

# Cria a Session Local (conexão com o banco)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Modelo Pydantic (para requisições e respostas)
class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        orm_mode = True

# Dependência de sessão (injeção de dependência)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- ROTAS ----------

# Rota para criar um novo usuário
@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    new_user = User(name=user.name, email=user.email, password=user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# Rota para listar todos os usuários
@router.get("/", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


# Rota para buscar um usuário por ID
@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return user


# Rota para deletar um usuário
@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    db.delete(user)
    db.commit()
    return {"message": "Usuário deletado com sucesso"}

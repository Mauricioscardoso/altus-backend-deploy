from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.job_model import Job

router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.get("/")
def listar_vagas(db: Session = Depends(get_db)):
    return db.query(Job).all()

@router.get("/{job_id}")
def obter_vaga(job_id: int, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")
    return vaga

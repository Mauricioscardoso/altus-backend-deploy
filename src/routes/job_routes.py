from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.job_model import Job
from src.schemas.job_schema import JobSchema, JobCreateSchema

router = APIRouter(prefix="/jobs", tags=["Jobs"])

# Listar vagas
@router.get("/", response_model=list[JobSchema])
def listar_vagas(db: Session = Depends(get_db)):
    return db.query(Job).all()

# Obter vaga por ID
@router.get("/{job_id}", response_model=JobSchema)
def obter_vaga(job_id: int, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")
    return vaga

# Criar vaga
@router.post("/", response_model=JobSchema)
def criar_vaga(vaga: JobCreateSchema, db: Session = Depends(get_db)):
    nova_vaga = Job(title=vaga.title, description=vaga.description)
    db.add(nova_vaga)
    db.commit()
    db.refresh(nova_vaga)
    return nova_vaga

# Deletar vaga
@router.delete("/{job_id}")
def deletar_vaga(job_id: int, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")

    db.delete(vaga)
    db.commit()
    return {"message": "Vaga deletada com sucesso", "job_id": job_id}

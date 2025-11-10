from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.candidate_model import Candidate
from src.models.job_model import Job

router = APIRouter(prefix="/jobs", tags=["Candidates"])

# 🔹 Listar candidatos por vaga
@router.get("/{job_id}/candidates")
def listar_candidatos(job_id: int, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")
    return vaga.candidates

# 🔹 Adicionar um candidato a uma vaga
@router.post("/{job_id}/candidates")
def adicionar_candidato(job_id: int, name: str, email: str, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")

    candidato = Candidate(name=name, email=email, job_id=job_id)
    db.add(candidato)
    db.commit()
    db.refresh(candidato)
    return candidato

# 🔹 Atualizar status de um candidato
@router.put("/candidates/{candidate_id}/status")
def atualizar_status(candidate_id: int, status: str, db: Session = Depends(get_db)):
    candidato = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato não encontrado")

    candidato.status = status
    db.commit()
    db.refresh(candidato)
    return {"message": f"Status atualizado para '{status}'", "candidato": candidato}

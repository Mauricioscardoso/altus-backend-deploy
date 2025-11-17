from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.candidate_model import Candidate
from src.models.job_model import Job
from fastapi import Query
from src.schemas.candidate_schema import (
    CandidateSchema,
    CandidateCreateSchema,
    CandidateStatusUpdate
)

router = APIRouter(tags=["Candidates"])

# --- Candidatos por vaga (prefixo jobs) ---
@router.get("/jobs/{job_id}/candidates", response_model=list[CandidateSchema])
def listar_candidatos(job_id: int, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")
    return vaga.candidates

@router.post("/jobs/{job_id}/candidates", response_model=CandidateSchema)
def adicionar_candidato(job_id: int, candidato: CandidateCreateSchema, db: Session = Depends(get_db)):
    vaga = db.query(Job).filter(Job.id == job_id).first()
    if not vaga:
        raise HTTPException(status_code=404, detail="Vaga não encontrada")

    novo = Candidate(
        name=candidato.name,
        email=candidato.email,
        phone=candidato.phone,
        job_id=job_id
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


# --- Rotas diretas de candidatos (prefixo /candidates) ---
@router.put("/candidates/{candidate_id}/status", response_model=CandidateSchema)
def atualizar_status(candidate_id: int, data: CandidateStatusUpdate, db: Session = Depends(get_db)):
    candidato = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato não encontrado")

    candidato.status = data.status
    db.commit()
    db.refresh(candidato)
    return candidato


@router.delete("/candidates/{candidate_id}")
def deletar_candidato(candidate_id: int, db: Session = Depends(get_db)):
    candidato = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato não encontrado")

    db.delete(candidato)
    db.commit()
    return {"message": "Candidato deletado com sucesso", "id": candidate_id}
@router.get("/candidates", response_model=list[CandidateSchema])
def listar_candidatos_filtrados(
    status: str | None = Query(None),
    name: str | None = Query(None),
    job_id: int | None = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Candidate)

    if status:
        query = query.filter(Candidate.status.ilike(f"%{status}%"))

    if name:
        query = query.filter(Candidate.name.ilike(f"%{name}%"))

    if job_id:
        query = query.filter(Candidate.job_id == job_id)

    return query.all()
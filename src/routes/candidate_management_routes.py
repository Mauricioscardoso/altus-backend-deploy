from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.candidate_model import Candidate
from src.schemas.candidate_schema import CandidateStatusUpdate

router = APIRouter(prefix="/candidates", tags=["Candidates"])

@router.put("/{candidate_id}/status")
def atualizar_status(candidate_id: int, data: CandidateStatusUpdate, db: Session = Depends(get_db)):
    candidato = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato não encontrado")

    candidato.status = data.status
    db.commit()
    db.refresh(candidato)
    return {"message": f"Status atualizado para '{data.status}'", "candidato": candidato}

@router.delete("/{candidate_id}")
def deletar_candidato(candidate_id: int, db: Session = Depends(get_db)):
    candidato = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato não encontrado")

    db.delete(candidato)
    db.commit()
    return {"message": "Candidato deletado com sucesso", "id": candidate_id}

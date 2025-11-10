from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)

    # 🔹 Novo campo para relacionamento com a vaga
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)

    # 🔹 Cria o vínculo de volta com o modelo Job
    job = relationship("Job", back_populates="candidates")

    # 🔹 Status do processo seletivo
    status = Column(String(50), default="Em Triagem")

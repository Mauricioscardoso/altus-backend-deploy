from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Vaga(Base):
    __tablename__ = "vagas"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    descricao = Column(String)

    candidatos = relationship("Candidato", back_populates="vaga", cascade="all, delete")

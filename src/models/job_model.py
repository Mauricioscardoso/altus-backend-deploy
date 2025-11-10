from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from src.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)

    # 🔹 Relacionamento inverso com Candidate
    # Uma vaga pode ter vários candidatos
    candidates = relationship("Candidate", back_populates="job")

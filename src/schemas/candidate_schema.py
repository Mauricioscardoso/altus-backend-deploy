from pydantic import BaseModel

class CandidateBase(BaseModel):
    name: str
    email: str
    phone: str | None = None


class CandidateCreateSchema(CandidateBase):
    pass


class CandidateStatusUpdate(BaseModel):
    status: str


class CandidateSchema(CandidateBase):
    id: int
    status: str
    job_id: int | None

    class Config:
        from_attributes = True

from pydantic import BaseModel

class JobBase(BaseModel):
    title: str
    description: str | None = None


class JobCreateSchema(JobBase):
    pass


class JobSchema(JobBase):
    id: int

    class Config:
        from_attributes = True  # substitui orm_mode no Pydantic v2

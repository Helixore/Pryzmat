from models.stubs import SubjectStub, UserBasicStub
from pydantic import BaseModel
from typing import List

class GradeCreate(BaseModel):
    value: float
    weight: float
    description: str | None = None
    subject_id: int
    student_id: int

class GradeUpdate(BaseModel):
    value: float | None = None
    weight: float | None = None
    description: str | None = None

class GradeView(BaseModel):
    id: int
    value: float
    weight: float
    description: str | None = None
    subject_id: SubjectStub
    student: UserBasicStub
from models.stubs import UserBasicStub, SubjectStub
from pydantic import BaseModel
from typing import List

class SubstitutionCreate(BaseModel):
    date_from: str
    date_to: str
    substituted_teacher_id: int
    teacher_substituded_for_id: int
    subject_id: int

class SubstitutionUpdate(BaseModel):
    date_from: str | None = None
    date_to: str | None = None
    substituted_teacher_id: int | None = None

class SubstitutionView(BaseModel):
    id: int
    date_from: str
    date_to: str
    substituted_teacher: UserBasicStub
    teacher_substituded_for_id: UserBasicStub
    subject: SubjectStub
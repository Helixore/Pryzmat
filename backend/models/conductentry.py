from models.stubs import UserBasicStub
from db_models.models import ConductEntryType
from pydantic import BaseModel
from typing import List

class ConductEntryCreate(BaseModel):
    message: str
    type_of_entry: ConductEntryType
    points: int
    student_id: int

class ConductEntryUpdate(BaseModel):
    message: str | None = None
    type_of_entry: ConductEntryType | None = None
    points: int | None = None

class ConductEntryView(BaseModel):
    id: int
    message: str
    type_of_entry: ConductEntryType
    points: int
    student: UserBasicStub
    teacher: UserBasicStub
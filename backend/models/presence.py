from models.stubs import LessonStub, UserBasicStub
from pydantic import BaseModel
from typing import List

class PresenceCreate(BaseModel):
    date: str
    present: bool
    lesson_id: int
    student_id: int

class PresenceUpdate(BaseModel):
    present: bool | None = None
    excused: bool | None = None

class PresenceView(BaseModel):
    id: int
    date: str
    present: bool
    excused: bool
    lesson: LessonStub
    student_id: UserBasicStub
from models.stubs import SubjectStub, ScheduleStub
from datetime import datetime
from pydantic import BaseModel
from typing import List

class LessonCreate(BaseModel):
    theme: str
    completed: bool = False
    dateTimeFrom: datetime
    dateTimeTo: datetime
    schedule_id: int
    subject_id: int

class LessonUpdate(BaseModel):
    theme: str | None = None
    completed: bool | None = None
    dateTimeFrom: datetime | None = None
    dateTimeTo: datetime | None = None

class LessonView(BaseModel):
    id: int
    theme: str
    completed: bool
    dateTimeFrom: datetime
    dateTimeTo: datetime
    schedule: ScheduleStub
    subject: SubjectStub
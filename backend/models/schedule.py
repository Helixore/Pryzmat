from datetime import date
from models.stubs import StudentClassStub, LessonStub
from pydantic import BaseModel
from typing import List

class ScheduleView(BaseModel):
    id: int
    semester: str
    date_from: date
    date_to: date
    approved: bool
    student_class: StudentClassStub
    lessons: List["LessonStub"] | None = None
    
class ScheduleCreate(BaseModel):
    semester: str
    date_from: date
    date_to: date
    approved: bool
    student_class_id: int
    generate: bool = False
    daily_limit_weight: int | None = 16
    teacher_wear_threshold: int | None = 10
    daily_lesson_target: int | None = 7
    default_lesson_duration: int | None = 45


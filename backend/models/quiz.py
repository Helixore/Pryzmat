from models.stubs import LessonStub
from db_models.models import QuizType
from pydantic import BaseModel
from typing import List

class QuizCreate(BaseModel):
    name: str
    type: QuizType
    lesson_id: int

class QuizUpdate(BaseModel):
    name: str | None = None
    type: QuizType | None = None

class QuizView(BaseModel):
    id: int
    name: str
    type: QuizType
    lesson: LessonStub

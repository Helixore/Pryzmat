from psycopg.types import none
from pydantic import BaseModel
from typing import List
from models.stubs import UserBasicStub, StudentClassStub, LessonStub, GradeStub, PresenceStub, SubstitutionStub

class SubjectCreate(BaseModel):
    name: str
    hours: int
    difficulty: int
    teacher: UserBasicStub | None = None
    student_class: StudentClassStub | None = None
    lessons: List[LessonStub] | None = None
    grades: List[GradeStub] | None = None
    presences: List[PresenceStub] | None = None
    substitutions: List[SubstitutionStub] | None = None

class SubjectView(BaseModel):
    id: int
    name: str
    hours: int
    difficulty: int
    teacher: UserBasicStub | None = None

class SubjectDetailedView(SubjectView):
    student_class: StudentClassStub | None = None
    lessons: List[LessonStub] | None = None
    grades: List[GradeStub] | None = None
    presences: List[PresenceStub] | None = None
    substitutions: List[SubstitutionStub] | None = None

class SubjectUpdate(BaseModel):
    name: str | None = None
    hours: int | None = None
    difficulty: int | None = None
    teacher: UserBasicStub | None = None
from db_models.models import QuizType, ConductEntryType
from datetime import datetime, date
from pydantic import BaseModel, Field

class StudentStub(BaseModel):
    id: int
    student_id: str
    firstName: str
    lastName: str

class StudentClassStub(BaseModel):
    id: int
    year: int
    symbol: str

class LessonStub(BaseModel):
    id: int
    theme: str
    completed: bool
    dateTimeFrom: datetime
    dateTimeTo: datetime

class QuizStub(BaseModel):
    id: int
    name: str
    type: QuizType
    timestamp: datetime

class PresenceStub(BaseModel):
    id: int
    present: bool
    excused: bool
    date_of_issue: datetime

class SubjectStub(BaseModel):
    id: int
    name: str
    hours: int

class UserBasicStub(BaseModel):
    id: int
    firstName: str
    lastName: str
    email: str

class UserExtendedStub(UserBasicStub):
    PESEL: str
    address: str

class StudentExtendedStub(UserExtendedStub):
    date_of_birth: datetime

class GradeStub(BaseModel):
    id: int
    value: float
    description: str | None = None
    date_of_issue: datetime

class ContactEntryStub(BaseModel):
    id: int
    message: str
    type_of_entry: ConductEntryType
    points: int
    
class SubstitutionStub(BaseModel):
    id: int
    date_from: date
    date_to: date
    substituted_teacher: UserBasicStub
    teacher_substituded_for: UserBasicStub

class ScheduleBasicStub(BaseModel):
    id: int
    semester: str
    date_from: date
    date_to: date

class ScheduleExtendedStub(ScheduleBasicStub):
    approved: bool
    disabled: bool

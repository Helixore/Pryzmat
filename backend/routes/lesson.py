from packaging import tags
from sqlalchemy.orm import selectinload
from sqlalchemy import select, or_
from database import get_session
from backend.models.lesson import LessonView, LessonCreate
from db_models.models import User, UserRole, Lesson, Schedule, StudentClass, Student, Parent, Subject, Teacher, Substitution
from auth import get_current_active_user
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter("/lesson")

@router.get("/all", tags=["Lesson", "Get", "All"])
def get_all_lessons(current_user: Annotated[User, Depends(get_current_active_user)], page: int = 1, items: int = 20) -> List[LessonView]:
    if not page > 0 or not items > 0:
        raise HTTPException(400, "Bad query parameters")
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).limit(items).offset((page - 1) * items)
            lessons = session.execute(query).scalars().all()
            return lessons
    elif current_user.role in (UserRole.PARENT, UserRole.STUDENT):
        with get_session() as session:
            if current_user.role == UserRole.STUDENT:
                query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).where(Lesson.schedule.has(Schedule.student_class.has(StudentClass.students.any(Student.id == current_user.id)))).limit(items).offset((page - 1) * items)
                lessons = session.execute(query).scalars().all()
                return lessons
            elif current_user.role == UserRole.PARENT:
                query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).where(Lesson.schedule.has(Schedule.student_class.has(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id))))).limit(items).offset((page - 1) * items)
                lessons = session.execute(query).scalars().all()
                return lessons
    else:
        raise HTTPException(401, "You don't have permission to view lessons.")

@router.get("/{lesson_id}", tags=["Lesson", "Get", "One"])
def get_one_lesson(lesson_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> LessonView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).where(Lesson.id == lesson_id)
            lesson = session.execute(query).scalars().one_or_none()
            if not lesson:
                raise HTTPException(404, "No lesson found with given Id.")
            return lesson
    elif current_user.role in (UserRole.PARENT, UserRole.STUDENT):
        with get_session() as session:
            if current_user.role == UserRole.STUDENT:
                query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).where(Lesson.schedule.has(Schedule.student_class.has(StudentClass.students.any(Student.id == current_user.id))) & (Lesson.id == lesson_id))
                lesson = session.execute(query).scalars().one_or_none()
                if not lesson:
                    raise HTTPException(404, "No such lesson or no permission to view this lesson")
                return lesson
            elif current_user.role == UserRole.PARENT:
                query = select(Lesson).options(selectinload(Lesson.schedule), selectinload(Lesson.subject)).where(Lesson.schedule.has(Schedule.student_class.has(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id)))) & (Lesson.id == lesson_id))
                lesson = session.execute(query).scalars().one_or_none()
                if not lesson:
                    raise HTTPException(404, "No such lesson or no permission to view this lesson")
                return lesson
    else:
        raise HTTPException(401, "You don't have permission to view lessons.")

@router.post("/create", tags=["Lesson", "Create"])
def create_lesson(data: LessonCreate, current_user: Annotated[User, Depends(get_current_active_user)]) -> LessonView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = select(Schedule).where(Schedule.id == data.schedule_id)
            schedule = session.execute(query).scalars().one_or_none()
            if not schedule:
                raise HTTPException(400, "Schedule not found.")
            query = select(Subject).where(Subject.id == data.subject_id)
            subject = session.execute(query).scalars().one_or_none()
            if not subject:
                raise HTTPException(400, "Subject not found")
            newLesson = Lesson()
            newLesson.dateTimeFrom = data.dateTimeFrom
            newLesson.dateTimeTo = data.dateTimeTo
            newLesson.theme = data.theme
            newLesson.completed = False
            newLesson.subject = subject
            newLesson.schedule = schedule
            session.add(newLesson)
            session.flush()
            return newLesson
    else:
        raise HTTPException(401, "You don't have permission to create lessons.")
            

@router.patch("/{lesson_id}/complete", tags=["Lesson", "Complete"])
def complete_lesson(lesson_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> LessonView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.TEACHER):
        with get_session() as session:
            if current_user.role == UserRole.TEACHER:
                conditions = (or_(Lesson.subject.has((Subject.teacher.has(Teacher.id == current_user.id))), (Lesson.subject.has(Subject.substitutions.any(Substitution.substitute_teacher.has(Teacher.id == current_user.id))))) & (Lesson.id == lesson_id))
            else:
                conditions = (Lesson.id == lesson_id)
            query = select(Lesson).options(selectinload(Lesson.subject), selectinload(Lesson.schedule)).where(conditions)
            lesson = session.execute(query).scalars().one_or_none()
            if not lesson:
                raise HTTPException(404, "Lesson not found.")
            lesson.completed = True
            session.flush()
            return lesson
    else:
        raise HTTPException(401, "You don't have permission to complete this lesson.")

@router.delete("/{lesson_id}/disable", tags=["Lesson", "Disable"])
def delete_lesson(lesson_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> LessonView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = select(Lesson).options(selectinload(Lesson.subject), selectinload(Lesson.schedule)).where(Lesson.id == lesson_id)
            lesson = session.execute(query).scalars().one_or_none()
            if not lesson:
                raise HTTPException(404, "Lesson not found.")
            lesson.disabled = True
            session.flush()
            return lesson
    else:
        raise HTTPException(401, "You don't have permission to disable this lesson.")
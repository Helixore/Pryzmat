from sqlalchemy.orm import selectinload
from backend.db_models.models import Student
from fastapi.exceptions import HTTPException
from sqlalchemy import select, or_, case
from typing import Annotated, List
from db_models.models import User, UserRole, Subject, StudentClass, Parent, Teacher
from models.subject import SubjectView, SubjectDetailedView, SubjectUpdate
from fastapi import APIRouter, Depends
from auth import get_current_active_user
from database import get_session

router = APIRouter("/subject")


@router.get("/all", tags=["Subject", "Get", "All"])
def get_all_subject(current_user: Annotated[User, Depends(get_current_active_user)], page: int = 1, items: int = 20) -> List[SubjectView]:
    if not page > 0 or not items > 0:
        raise HTTPException(400, "Bad query parameters")
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(Subject).options(selectinload(Subject.teacher)).limit(items).offset((page - 1) * items)
            subjects = session.execute(query).scalars().all()
            return subjects
    else:
        with get_session() as session:
            if current_user.role == UserRole.STUDENT:
                conditions = (Subject.student_class.any(StudentClass.students.any(Student.id == current_user.id)))
            if current_user.role == UserRole.PARENT:
                conditions = (Subject.student_class.any(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id))))
            if current_user.role == UserRole.TEACHER:
                is_subject_teacher = (Subject.teacher.any(Teacher.id == current_user.id))
                is_homeroom_teacher = (Subject.student_class.any(StudentClass.homeroom_teacher.has(Teacher.id == current_user.id)))
                query = (select(Subject,
                                case(
                                (is_subject_teacher, "subject_teacher"),
                                (is_homeroom_teacher, "homeroom_teacher"),
                            ).label("teacher_role"))
                            .options(selectinload(Subject.teacher))
                            .where(
                                or_(
                                    is_subject_teacher,
                                    is_homeroom_teacher
                                )
                            )
                            .limit(items)
                            .offset((page-1) * items)
                        )
                subjects = session.execute(query).scalars().all()
                return subjects
            query = select(Subject).where(conditions).limit(items).offset((page - 1) * items)
            subjects = session.execute(query).scalars().all()
            return subjects

@router.get("/{subject_id}", tags=["Subject", "Get", "One"])
def get_one_subject(subject_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> SubjectDetailedView:
    query_options = (selectinload(Subject.teacher), selectinload(Subject.lessons), selectinload(Subject.grades), selectinload(Subject.substitutions))
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(Subject).options(query_options).where(Subject.id == subject_id)
            subject = session.execute(query).scalars().one_or_none()
            if not subject:
                raise HTTPException(404, "Subject not found")
            else:
                return subject
    else:
        with get_session() as session:
            if current_user.role == UserRole.STUDENT:
                condition = (Subject.student_class.any(StudentClass.students.any(Student.id == current_user.id)) & (Subject.id == subject_id))
            if current_user.role == UserRole.PARENT:
                condition = (Subject.student_class.any(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id))) & (Subject.id == subject_id))
            if current_user.role == UserRole.TEACHER:
                condition = (or_((Subject.teacher.has(Teacher.id == current_user.id)), (Subject.student_class.has(StudentClass.homeroom_teacher.has(Teacher.id == current_user.id)))) 
                                                & (Subject.id == subject_id))
            query = select(Subject).options(query_options).where(condition)
            subject = session.execute(query).scalars().one_or_none()
            if not subject:
                raise HTTPException(404, "Subject not found or user not permitted to view it.")
            return subject 

@router.patch("/{subject_id}/update", tags=["Subject", "Update"])
def update_subject(subject_id: int, data: SubjectUpdate, current_user: Annotated[User, Depends(get_current_active_user)]) -> SubjectView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = select(Subject).where(Subject.id == subject_id)
            subject = session.execute(query).scalars().one_or_none()
            if not subject:
                raise HTTPException(404, "Subject not found")
            if data.name:
                subject.name = data.name
            if data.hours:
                subject.name = data.hours
            if data.difficulty:
                subject.difficulty = data.difficulty
            if data.teacher:
                query = select(Teacher).where(Teacher.id == data.teacher.id)
                newTeacher = session.execute(query).scalars().one_or_none()
                if not newTeacher:
                    raise HTTPException(400, "Bad request (Teacher does not exist).")
                subject.teacher = newTeacher
            session.flush()
            return subject
    else:
        raise HTTPException(401, "You have no permission for updating this subject.")

@router.delete("/{subject_id}/disable", tags=["Subject", "Disable"])
def disable_subject(subject_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> SubjectView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = select(Subject).where(Subject.id == subject_id)
            subject = session.execute(query).scalars().one_or_none()
            if not subject:
                raise HTTPException(404, "Subject not found")
            subject.disabled = True
            session.flush()
            return subject
    else:
        raise HTTPException(401, "You have no permission to disable this subject.")
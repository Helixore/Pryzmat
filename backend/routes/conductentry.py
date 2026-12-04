from backend.db_models.models import Student, Parent
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import get_session
from db_models.models import User, UserRole, ConductEntry, Teacher
from typing import Annotated, List
from backend.models.conductentry import ConductEntryView, ConductEntryCreate
from auth import get_current_active_user
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter("/conductentry")

@router.get("/all", tags=["ConductEntry", "Get", "All"])
def get_all_entries(current_user: Annotated[User, Depends(get_current_active_user)]) -> List[ConductEntryView]:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(ConductEntry).options(selectinload(ConductEntry.student), selectinload(ConductEntry.teacher))
            conduct_entries = session.execute(query).scalars().all()
            return conduct_entries
    else:
        if current_user.role == UserRole.STUDENT:
            conditions = (ConductEntry.student.has(Student.id == current_user.id))
        elif current_user.role == UserRole.TEACHER:
            conditions = (ConductEntry.teacher.has(Teacher.id == current_user.id))
        elif current_user.role == UserRole.PARENT:
            conditions = (ConductEntry.student.has(Student.parents.any(Parent.id == current_user.id)))
        else:
            raise HTTPException(401, "You don't have permission to view conduct entries")
        with get_session() as session:
            query = select(ConductEntry).options(selectinload(ConductEntry.student), selectinload(ConductEntry.teacher)).where(conditions)
            conduct_entries = session.execute(query).scalars().all()
            return conduct_entries

@router.get("/{ce_id}", tags=["ConductEntry", "Get", "Single"])
def get_entry(ce_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> ConductEntryView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.WORKER):
        with get_session() as session:
            query = select(ConductEntry).options(selectinload(ConductEntry.student), selectinload(ConductEntry.teacher)).where(ConductEntry.id == ce_id)
            conduct_entry = session.execute(query).scalars().one_or_none()
            if not conduct_entry:
                raise HTTPException(404, "Conduct entry not found.")
            return conduct_entry
    else:
        if current_user.role == UserRole.STUDENT:
            conditions = ((ConductEntry.student.has(Student.id == current_user.id)) & (ConductEntry.id == ce_id))
        elif current_user.role == UserRole.TEACHER:
            conditions = ((ConductEntry.teacher.has(Teacher.id == current_user.id)) & (ConductEntry.id == ce_id))
        elif current_user.role == UserRole.PARENT:
            conditions = ((ConductEntry.student.has(Student.parents.any(Parent.id == current_user.id))) & (ConductEntry.id == ce_id))
        else:
            raise HTTPException(401, "You don't have permission to view this conduct entry")
        with get_session() as session:
            query = select(ConductEntry).options(selectinload(ConductEntry.student), selectinload(ConductEntry.teacher)).where(conditions)
            conduct_entry = session.execute(query).scalars().one_or_none()
            if not conduct_entry:
                raise HTTPException(404, "Conduct entry not found.")
            return conduct_entry

@router.post("/create", tags=["ConductEntry", "Register"])
def register_ce(data: ConductEntryCreate, current_user: Annotated[User, Depends(get_current_active_user)]) -> ConductEntryView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.TEACHER):
        with get_session() as session:
            query = select(Student).where(Student.id == data.student_id)
            student = session.execute(query).scalars().one_or_none()
            if not student:
                raise HTTPException(400, "Student not found.")
            newCE = ConductEntry()
            newCE.message = data.message
            newCE.type_of_entry = data.type_of_entry
            newCE.points = data.points
            newCE.teacher_id = current_user.id
            newCE.student_id = student.id
            newCE.student = student
            session.add(newCE)
            session.flush()
            return newCE
    else:
        raise HTTPException(401, "You don't have permission to create conduct entries.")

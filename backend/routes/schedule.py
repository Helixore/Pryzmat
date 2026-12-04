from models.stubs import ScheduleExtendedStub
from backend.models.stubs import ScheduleBasicStub
from backend.db_models.models import Parent
from db_models.models import User, UserRole, Schedule, StudentClass, Student, Subject, Teacher, Break
from models.schedule import ScheduleView, ScheduleCreate
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import selectinload
from sqlalchemy import select, update
from typing import List, Annotated
from helpers.generators import generate_daily_schedule, generate_schedule

from auth import get_current_active_user
from database import get_session

router = APIRouter(prefix="/schedule")
@router.get("/all", tags=["Schedule", "View", "All"])
def get_schedules(current_user: Annotated[User, Depends(get_current_active_user)]) -> List[ScheduleExtendedStub]:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.TEACHER):
        with get_session() as session:
            schedules = session.execute(select(Schedule)).scalars().all()
            return schedules
    else:
        with get_session() as session:
            if isinstance(current_user, Parent):
                schedules = session.execute(select(Schedule).where(Schedule.student_class.has(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id))))).scalars().all()
                return schedules
            elif isinstance(current_user, Student):
                schedules = session.execute(select(Schedule).where(Schedule.student_class.has(StudentClass.students.any(Student.id == current_user.id)))).scalars().all()
                return schedules
            else:
                raise HTTPException(401, "You don't have permission to view schedules.")

@router.get("/{schedule_id}", tags=["Schedule", "View", "Details"])
def get_schedule(schedule_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> ScheduleView:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL, UserRole.TEACHER):
        with get_session() as session:
            query = select(Schedule).options(selectinload(Schedule.student_class), selectinload(Schedule.lessons)).where(Schedule.id == schedule_id)
            schedule = session.execute(query).scalars().one_or_none()
            if not schedule:
                raise HTTPException(404, "Schedule not found")
            return schedule
    elif current_user.role in (UserRole.STUDENT, UserRole.PARENT):
        with get_session() as session:
            if isinstance(current_user, Student):
                query = select(Schedule).options(selectinload(Schedule.student_class), selectinload(Schedule.lessons)).where((Schedule.id == schedule_id) & (Schedule.student_class.has(StudentClass.students.any(Student.id == current_user.id))))
                schedule = session.execute(query).scalars().one_or_none()
                if not schedule:
                    raise HTTPException(404, "Schedule not found")
                return schedule
            elif isinstance(current_user, Parent):
                query = select(Schedule).options(selectinload(Schedule.student_class), selectinload(Schedule.lessons)).where((Schedule.id == schedule_id) & (Schedule.student_class.has(StudentClass.students.any(Student.parents.any(Parent.id == current_user.id)))))
                schedule = session.execute(query).scalars().one_or_none()
                if not schedule:
                    raise HTTPException(404, "Schedule not found")
                return schedule
            else:
                raise HTTPException(401, "You don't have permission to view schedules.")

@router.post("/create", tags=["Schedule", "Create"])
def create_schedule(data: ScheduleCreate, current_user: Annotated[User, Depends(get_current_active_user)]) -> ScheduleExtendedStub:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            studentClass = session.execute(select(StudentClass).where(StudentClass.id == data.student_class_id)).scalars().one_or_none()
            if not studentClass:
                raise HTTPException(404, "Student class not found.")
            existingSchedules = session.execute(select(Schedule).where(Schedule.student_class.has(StudentClass.id == data.student_class_id))).scalars().all()
            if existingSchedules:
                raise HTTPException(401, "Schedule for this student class already exists.")
            if not data.generate:
                newSchedule = Schedule()
                newSchedule.semester = data.semester
                newSchedule.date_from = data.date_from
                newSchedule.date_to = data.date_to
                newSchedule.approved = False
                newSchedule.student_class_id = studentClass.id
                newSchedule.student_class = studentClass
                newSchedule.lessons = []
                session.add(newSchedule)
                session.flush()
                return newSchedule
            else:
                newSchedule = Schedule()
                newSchedule.semester = data.semester
                newSchedule.date_from = data.date_from
                newSchedule.date_to = data.date_to
                newSchedule.approved = False
                newSchedule.student_class_id = studentClass.id
                newSchedule.student_class = studentClass
                newSchedule.lessons = []
                session.add(newSchedule)
                session.flush()
                session.refresh(newSchedule)
                query = select(Subject).options(selectinload(Subject.student_class), selectinload(Subject.teacher)).where(Subject.student_class.has(StudentClass.id == studentClass.id))
                subjects: List[Subject] = session.execute(query).scalars().all()
                teacher_weight: dict[Teacher, int] = {}
                for subject in subjects:
                    teacher = subject.teacher
                    if not teacher:
                        continue
                    if teacher_weight.get(teacher):
                        teacher_weight[teacher] = teacher_weight[teacher] + 1
                    else:
                        teacher_weight[teacher] = 1
                
                breaks = session.execute(select(Break)).scalars().all()
                lessons = generate_schedule(subjects, teacher_weight, newSchedule, breaks, data.daily_limit_weight, data.teacher_wear_threshold, data.daily_lesson_target, data.default_lesson_duration)
                for array in lessons:
                    session.add_all(array)
                    newSchedule.lessons = newSchedule.lessons + array
                    session.flush()
                return newSchedule
    else:
        raise HTTPException(401, "You're not authorized to create schedules.")

                
@router.patch("/{schedule_id}/approve", tags=["Schedule", "Approve"])
def approve_schedule(schedule_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> ScheduleExtendedStub:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = select(Schedule).where(Schedule.id == schedule_id)
            schedule = session.execute(query).scalars().one_or_none()
            if not schedule:
                raise HTTPException(404, "Schedule not found")
            if schedule.approved:
                raise HTTPException(400, "Schedule already approved.")
            schedule.approved = True
            session.flush()
            return schedule
    else:
        raise HTTPException(401, "You're not authorized to approvie the schedule.")

@router.delete("/{schedule_id}/delete", tags=["Schedule", "Delete"])
def disable_schedule(schedule_id: int, current_user: Annotated[User, Depends(get_current_active_user)]) -> ScheduleExtendedStub:
    if current_user.role in (UserRole.ADMIN, UserRole.PRINCIPAL):
        with get_session() as session:
            query = update(Schedule).where(Schedule.id == schedule_id).values(disabled=True).returning(Schedule)
            result = session.execute(query).scalars().one_or_none()
            session.flush()
            if result is None:
                raise HTTPException(404, "Schedule not found")
            else:
                return result



from datetime import date
import datetime
from db_models.models import Teacher, Subject, Lesson, Schedule, Break
import random, string
from typing import List

def return_registration_code(length=32):
    """Generates a random registration code of specified length."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def generate_schedule(subjects: List[Subject], teachers: List[(Teacher, int)], schedule: Schedule, breaks: List[Break], daily_limit_weight: int, teacher_wear_threshold: int, daily_lesson_target: int = 7, default_lesson_duration: int = 45):
    def is_weekday(d: datetime.date):
        return d.weekday() <= 4
    schedule_lessons: List[List[Lesson]] = {}
    total_days = (schedule.date_to - schedule.date_from).days + 1
    weight_limit = daily_limit_weight
    for day in range(total_days):
        current_day = schedule.date_from + datetime.timedelta(days=day)
        if not is_weekday(current_day):
            weight_limit = 0
            continue
        if day != 0:
            weight_limit += daily_limit_weight
        lessons, d_t = generate_daily_schedule(current_day, subjects, teachers, schedule, breaks, weight_limit, teacher_wear_threshold, daily_lesson_target, default_lesson_duration)
        schedule_lessons.append(lessons)
        weight_limit = d_t

    return schedule_lessons

def make_lesson(dateTimeFrom: datetime, dateTimeTo: datetime, schedule: Schedule, subject: Subject):
    lesson = Lesson()
    lesson.theme = ""
    lesson.completed = False
    lesson.dateTimeFrom = dateTimeFrom
    lesson.dateTimeTo = dateTimeTo
    lesson.schedule = schedule
    lesson.subject = subject
    return lesson

def generate_daily_schedule(for_date: date, subjects: List[Subject], teachers: List[(Teacher, int)], schedule: Schedule, breaks: List[Break], daily_limit_weight: int, teacher_wear_threshold: int, daily_lesson_target: int = 7, default_lesson_duration: int = 45):
    current_lesson = 1
    d_l = daily_limit_weight
    today: List[Lesson] = []
    teacher_ordered: List[(Teacher, int)] = sorted(teachers, key=lambda item: item[1])
    subjects_by_difficulty: dict[int, list[Subject]] = {}
    timestamp: datetime.datetime = datetime.datetime.combine(for_date, datetime.time(8,0,0))
    for subject in subjects:
        subjects_by_difficulty.setdefault(subject.difficulty, []).append(subject)

    # Group available (teacher, weight) tuples by assigned subject
    teachers_by_subject_id: dict[int, list[tuple[Teacher, int]]] = {}
    for teacher, weight in teacher_ordered:
        for subject in teacher.subjects:
            teachers_by_subject_id.setdefault(subject.id, []).append(
                (teacher, weight)
            )

    def find_subject(difficulty: int | tuple[int, int] = 3):
        def find_teacher(l: Subject):
            teachers_available = teachers_by_subject_id.get(l.id, [])
            if not teachers_available:
                return None, None, 0
            
            teacher, weight = random.choice(teachers_available)
            return teacher, weight, len(teachers_available)
        def update_teacher_weights(sub: Subject, selected_teacher: Teacher):
            available = teachers_by_subject_id[sub.id]
            for index, (available_teacher, available_weight) in enumerate(available):
                if available_teacher.id == selected_teacher.id:
                    available[index] = (available_teacher, available_weight + 1)
                    
        subject_tries = 5
        difficulty_values = difficulty if isinstance(difficulty, tuple) else (difficulty,)
        candidates = [
            subject
            for value in difficulty_values
            for subject in subjects_by_difficulty.get(value, [])
        ]
        remaining_candidates = candidates.copy()
        while(subject_tries > 0 and remaining_candidates):
            if not candidates:
                break
            sub: Subject = random.choice(remaining_candidates)
            remaining_candidates.remove(sub)
            tries = 3
            while(tries > 0):
                teacher, weight, count = find_teacher(sub)
                if teacher is None:
                    tries = 0
                    continue
                if weight < teacher_wear_threshold:
                    update_teacher_weights(sub, teacher)
                    return sub
                else:
                    if count < 2:
                        tries = 0
                        continue
                    if tries > 0:
                        tries -= 1
            subject_tries -= 1
        return None
            

    while(d_l > 0):
        multiplier = d_l / daily_lesson_target
        if len(today) == 0:
            l = find_subject((1, 2))
            if l is None:
                break
            d_l -= l.difficulty
            break_after_lesson = next(
                (break_ for break_ in breaks if break_.after_lesson == current_lesson),
                None,
            )
            dtTo: datetime.datetime = timestamp + datetime.timedelta(minutes=default_lesson_duration)
            lesson = make_lesson(dateTimeFrom=timestamp, dateTimeTo=dtTo, schedule=schedule, subject=l)
            if break_after_lesson is not None:
                timestamp = dtTo + datetime.timedelta(minutes=break_after_lesson.interval)
            else:
                timestamp = dtTo + datetime.timedelta(minutes=10)
            today.append(lesson)
            current_lesson += 1
            continue
        else:
            retries = 0
            if int(multiplier) < 1:
                break
            while(retries < 3):
                l: Subject = find_subject(min(3, int(multiplier)))
                if l is None:
                    retries += 1
                    continue
                d_l -= l.difficulty
                break_after_lesson = next(
                    (break_ for break_ in breaks if break_.after_lesson == current_lesson),
                    None,
                )   
                dtTo = timestamp + datetime.timedelta(minutes=default_lesson_duration)
                lesson = make_lesson(dateTimeFrom=timestamp, dateTimeTo=dtTo, schedule=schedule, subject=l)
                if break_after_lesson is not None:
                    timestamp = dtTo + datetime.timedelta(minutes=break_after_lesson.interval)
                else:
                    timestamp = dtTo + datetime.timedelta(minutes=10)
                today.append(lesson)
                current_lesson += 1
                break
            else:
                break
    return today, d_l


                
            
            

            


            

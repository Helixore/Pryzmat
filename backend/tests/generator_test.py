import calendar
import datetime
import random

import pytest

from db_models.models import Schedule, Subject, Teacher, Break
import helpers.generators as generator_module
from helpers.generators import generate_daily_schedule, generate_schedule


@pytest.fixture
def schedule():
    return Schedule(
        semester="test",
        date_from=datetime.date(2026, 11, 30),
        date_to=datetime.date(2026, 11, 30),
        approved=False,
    )


@pytest.fixture
def subjects_and_teacher():
    teacher = Teacher(firstName="Test", lastName="Teacher")

    easy = Subject(name="Math", difficulty=1)
    medium = Subject(name="History", difficulty=2)
    hard = Subject(name="Physics", difficulty=3)

    easy.teacher = teacher
    medium.teacher = teacher
    hard.teacher = teacher

    return [easy, medium, hard], teacher


def test_basic_generation(
    schedule,
    subjects_and_teacher,
):
    subjects, teacher = subjects_and_teacher
    teachers = [(teacher, 0)]

    lessons, leftover_limit = generate_daily_schedule(
        for_date=datetime.datetime.now().date(),
        subjects=subjects,
        teachers=teachers,
        schedule=schedule,
        breaks=[],
        daily_limit_weight=5,
        teacher_wear_threshold=3,
        daily_lesson_target=7,
        default_lesson_duration=45,
    )

    assert len(lessons) > 0
    assert all(lesson.schedule is schedule for lesson in lessons)
    assert all(lesson.subject in subjects for lesson in lessons)
    assert sum(lesson.subject.difficulty for lesson in lessons) <= 5

    for previous, following in zip(lessons, lessons[1:]):
        assert previous.dateTimeTo <= following.dateTimeFrom


def test_lesson_break(schedule, subjects_and_teacher):
    subjects, teacher = subjects_and_teacher
    break_after_first = Break(interval=15, after_lesson=1)

    lessons, leftover_limit = generate_daily_schedule(
        for_date=datetime.datetime.now().date(),
        subjects=subjects,
        teachers=[(teacher, 0)],
        schedule=schedule,
        breaks=[break_after_first],
        daily_limit_weight=15,
        teacher_wear_threshold=3,
    )

    assert sum(
        lesson.subject.difficulty
        for lesson in lessons
    ) <= 15

    assert len(lessons) >= 2
    expected_start = lessons[0].dateTimeTo + datetime.timedelta(minutes=15)
    assert lessons[1].dateTimeFrom == expected_start


def test_uses_default_break(schedule, subjects_and_teacher):
    subjects, teacher = subjects_and_teacher

    lessons, leftover_limit = generate_daily_schedule(
        for_date=datetime.datetime.now().date(),
        subjects=subjects,
        teachers=[(teacher, 0)],
        schedule=schedule,
        breaks=[],
        daily_limit_weight=15,
        teacher_wear_threshold=3,
    )

    assert sum(
        lesson.subject.difficulty
        for lesson in lessons
    ) <= 15
    assert len(lessons) >= 2
    assert lessons[1].dateTimeFrom == (
        lessons[0].dateTimeTo + datetime.timedelta(minutes=10)
    )


@pytest.mark.parametrize(
    "difficulty",
    [1, 2, 3],
)
def test_first_lesson_difficulty_is_one_or_two(
    schedule,
    subjects_and_teacher,
    difficulty,
):
    subjects, teacher = subjects_and_teacher
    subject = next(
        item for item in subjects
        if item.difficulty == difficulty
    )

    lessons, leftover_limit = generate_daily_schedule(
        for_date=datetime.datetime.now().date(),
        subjects=[subject],
        teachers=[(teacher, 0)],
        schedule=schedule,
        breaks=[],
        daily_limit_weight=difficulty,
        teacher_wear_threshold=3,
    )

    if difficulty in (1, 2):
        assert lessons, leftover_limit
        assert lessons[0].subject.difficulty == difficulty
    else:
        assert lessons == []


def make_schedule(date):
    return Schedule(
        semester="test",
        date_from=date,
        date_to=date,
        approved=False,
    )


def test_generate_schedule_carries_weight_between_weekdays_and_resets_weekend(monkeypatch, subjects_and_teacher):
    subjects, teacher = subjects_and_teacher
    schedule = Schedule(
        semester="test",
        date_from=datetime.date(2026, 11, 26),
        date_to=datetime.date(2026, 12, 1),
        approved=False,
    )
    spent_weight = {
        datetime.date(2026, 11, 26): 4,
        datetime.date(2026, 11, 27): 10,
        datetime.date(2026, 11, 30): 2,
        datetime.date(2026, 12, 1): 1,
    }
    received_budgets = []

    def fake_generate_daily_schedule(
        for_date,
        subjects,
        teachers,
        schedule,
        breaks,
        daily_limit_weight,
        teacher_wear_threshold,
        daily_lesson_target,
        default_lesson_duration,
    ):
        received_budgets.append((for_date, daily_limit_weight))
        return [], daily_limit_weight - spent_weight[for_date]

    monkeypatch.setattr(
        generator_module,
        "generate_daily_schedule",
        fake_generate_daily_schedule,
    )

    generated = generate_schedule(
        subjects=subjects,
        teachers=[(teacher, 0)],
        schedule=schedule,
        breaks=[],
        daily_limit_weight=10,
        teacher_wear_threshold=3,
    )

    assert received_budgets == [
        (datetime.date(2026, 11, 26), 10),
        (datetime.date(2026, 11, 27), 16),
        (datetime.date(2026, 11, 30), 10),
        (datetime.date(2026, 12, 1), 18),
    ]
    assert list(generated) == [date for date, _ in received_budgets]


def test_week_generation(schedule, subjects_and_teacher):
    random.seed(42)
    subjects, teacher = subjects_and_teacher
    teachers = [(teacher, 0)]
    start_date = schedule.date_from

    total_lessons = []

    for day_offset in range(7):
        day_schedule = make_schedule(
            start_date + datetime.timedelta(days=day_offset)
        )

        lessons, leftover_limit = generate_daily_schedule(
            for_date=start_date + datetime.timedelta(days=day_offset),
            subjects=subjects,
            teachers=teachers,
            schedule=day_schedule,
            breaks=[],
            daily_limit_weight=15,
            teacher_wear_threshold=3,
            daily_lesson_target=7,
            default_lesson_duration=45,
        )

        assert isinstance(leftover_limit, int)
        assert sum(
            lesson.subject.difficulty
            for lesson in lessons
        ) <= 15
        assert all(lesson.schedule is day_schedule for lesson in lessons)
        assert all(lesson.subject in subjects for lesson in lessons)

        for previous, following in zip(lessons, lessons[1:]):
            assert previous.dateTimeTo <= following.dateTimeFrom

        total_lessons.extend(lessons)

    assert len(total_lessons) > 0


def test_month_generation(schedule, subjects_and_teacher):
    random.seed(42)
    subjects, teacher = subjects_and_teacher
    teachers = [(teacher, 0)]
    year = schedule.date_from.year
    month = schedule.date_from.month
    days_in_month = calendar.monthrange(year, month)[1]

    total_lessons = []

    for day in range(1, days_in_month + 1):
        day_schedule = make_schedule(datetime.date(year, month, day))

        lessons, leftover_limit = generate_daily_schedule(
            for_date=datetime.date(year, month, day),
            subjects=subjects,
            teachers=teachers,
            schedule=day_schedule,
            breaks=[],
            daily_limit_weight=15,
            teacher_wear_threshold=3,
            daily_lesson_target=7,
            default_lesson_duration=45,
        )

        assert isinstance(leftover_limit, int)
        assert sum(
            lesson.subject.difficulty
            for lesson in lessons
        ) <= 15
        assert all(lesson.schedule is day_schedule for lesson in lessons)
        assert all(lesson.subject in subjects for lesson in lessons)

        for previous, following in zip(lessons, lessons[1:]):
            assert previous.dateTimeTo <= following.dateTimeFrom

        total_lessons.extend(lessons)

    assert len(total_lessons) > 0
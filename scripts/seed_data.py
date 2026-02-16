import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "OBE.settings")

import django

django.setup()

from django.contrib.auth import get_user_model

from apps.courses.models import Assessment, Course, CourseGoal, Mapping
from apps.improvements.models import ImprovementPlan
from apps.scores.models import Score, Student


def seed():
    User = get_user_model()
    admin, _ = User.objects.get_or_create(
        username="admin",
        defaults={"email": "admin@gmail.com", "role": "admin", "is_staff": True, "is_superuser": True},
    )
    if not admin.password:
        admin.set_password("admin123")
        admin.save()

    teacher, _ = User.objects.get_or_create(
        username="teacher1",
        defaults={"email": "teacher1@example.com", "role": "teacher"},
    )
    if not teacher.password:
        teacher.set_password("teacher123")
        teacher.save()

    course, _ = Course.objects.get_or_create(
        name="Python 程序设计",
        semester="2025-2026-1",
        class_name="软工2022-1",
        teacher=teacher,
    )

    goals = [
        ("CO1", "掌握 Python 基础语法与数据结构"),
        ("CO2", "能够使用函数与模块组织程序"),
        ("CO3", "具备综合编程与问题求解能力"),
    ]
    goal_objs = []
    for code, name in goals:
        g, _ = CourseGoal.objects.get_or_create(course=course, code=code, defaults={"name": name})
        if g.name != name:
            g.name = name
            g.save(update_fields=["name"])
        goal_objs.append(g)

    assessments = [
        ("平时作业", "process", 100),
        ("课堂测验", "process", 100),
        ("期末考试", "final", 100),
    ]
    assess_objs = {}
    for name, typ, full in assessments:
        a, _ = Assessment.objects.get_or_create(
            course=course, name=name, defaults={"type": typ, "full_score": full}
        )
        if a.type != typ or a.full_score != full:
            a.type = typ
            a.full_score = full
            a.save(update_fields=["type", "full_score"])
        assess_objs[name] = a

    mappings = {
        "CO1": [("平时作业", 30), ("课堂测验", 20), ("期末考试", 50)],
        "CO2": [("平时作业", 20), ("课堂测验", 30), ("期末考试", 50)],
        "CO3": [("平时作业", 20), ("课堂测验", 20), ("期末考试", 60)],
    }

    for g in goal_objs:
        for assess_name, weight in mappings.get(g.code, []):
            Mapping.objects.update_or_create(
                goal=g, assessment=assess_objs[assess_name], defaults={"weight": weight}
            )

    students = [
        ("20220001", "张三"),
        ("20220002", "李四"),
        ("20220003", "王五"),
        ("20220004", "赵六"),
    ]
    for sno, name in students:
        Student.objects.get_or_create(student_no=sno, defaults={"name": name, "class_name": "软工2022-1"})

    scores = {
        "20220001": {"平时作业": 85, "课堂测验": 78, "期末考试": 90},
        "20220002": {"平时作业": 75, "课堂测验": 72, "期末考试": 80},
        "20220003": {"平时作业": 92, "课堂测验": 88, "期末考试": 95},
        "20220004": {"平时作业": 68, "课堂测验": 70, "期末考试": 76},
    }

    for sno, items in scores.items():
        student = Student.objects.get(student_no=sno)
        for assess_name, score in items.items():
            Score.objects.update_or_create(
                student=student,
                assessment=assess_objs[assess_name],
                defaults={"score": score, "full_score": 100},
            )

    ImprovementPlan.objects.get_or_create(
        goal=goal_objs[2],
        term="2025-2026-1",
        defaults={"content": "增加两次上机辅导，强化综合编程训练"},
    )

    print("Seed data OK.")


if __name__ == "__main__":
    seed()

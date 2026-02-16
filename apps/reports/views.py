from django.db.models import Avg
from django.shortcuts import get_object_or_404, render

from apps.courses.models import Course, CourseGoal
from apps.scores.models import Attainment, Student


def dashboard(request):
    return render(
        request,
        "dashboard.html",
        {
            "course_count": Course.objects.count(),
            "goal_count": CourseGoal.objects.count(),
            "assessment_count": sum(c.assessments.count() for c in Course.objects.all()),
            "student_count": Student.objects.count(),
        },
    )


def report_list(request):
    courses = Course.objects.all().order_by("-id")
    return render(request, "reports/report_list.html", {"courses": courses})


def course_report(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    goals = course.goals.all()
    data = []
    for goal in goals:
        avg_value = (
            Attainment.objects.filter(goal=goal).aggregate(avg=Avg("value")).get("avg")
        )
        data.append(
            {
                "goal": goal,
                "avg": round(avg_value or 0, 2),
                "threshold": goal.threshold_override or 80,
            }
        )
    return render(
        request,
        "reports/course_report.html",
        {"course": course, "data": data},
    )

# Create your views here.

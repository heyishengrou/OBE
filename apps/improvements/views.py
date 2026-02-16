from django.shortcuts import get_object_or_404, redirect, render

from apps.common.decorators import role_required
from apps.courses.models import CourseGoal

from .models import ImprovementPlan


@role_required("admin", "teacher")
def improvement_list(request):
    plans = ImprovementPlan.objects.select_related("goal", "goal__course").order_by("-id")
    return render(request, "improvements/improvement_list.html", {"plans": plans})


@role_required("admin", "teacher")
def improvement_create(request):
    goals = CourseGoal.objects.select_related("course").all()
    if request.method == "POST":
        goal_id = request.POST.get("goal_id")
        term = request.POST.get("term", "").strip()
        content = request.POST.get("content", "").strip()
        if goal_id and term and content:
            goal = get_object_or_404(CourseGoal, pk=goal_id)
            ImprovementPlan.objects.create(goal=goal, term=term, content=content)
            return redirect("improvement_list")
    return render(request, "improvements/improvement_form.html", {"goals": goals})

# Create your views here.

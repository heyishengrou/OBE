from django.shortcuts import get_object_or_404, redirect, render

from apps.common.decorators import role_required

from .forms import AssessmentForm, CourseForm, CourseGoalForm, MappingForm
from .models import Assessment, Course, CourseGoal, Mapping


@role_required("admin", "teacher")
def course_list(request):
    courses = Course.objects.all().order_by("-id")
    return render(request, "courses/course_list.html", {"courses": courses})


@role_required("admin", "teacher")
def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("course_list")
    else:
        form = CourseForm()
    return render(request, "courses/course_form.html", {"form": form})


@role_required("admin", "teacher")
def course_detail(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    goals = course.goals.all()
    assessments = course.assessments.all()
    mappings = Mapping.objects.filter(goal__course=course).select_related("goal", "assessment")
    return render(
        request,
        "courses/course_detail.html",
        {
            "course": course,
            "goals": goals,
            "assessments": assessments,
            "mappings": mappings,
        },
    )


@role_required("admin", "teacher")
def goal_create(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = CourseGoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.course = course
            goal.save()
            return redirect("course_detail", course_id=course.id)
    else:
        form = CourseGoalForm()
    return render(request, "courses/goal_form.html", {"form": form, "course": course})


@role_required("admin", "teacher")
def assessment_create(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = AssessmentForm(request.POST)
        if form.is_valid():
            assessment = form.save(commit=False)
            assessment.course = course
            assessment.save()
            return redirect("course_detail", course_id=course.id)
    else:
        form = AssessmentForm()
    return render(request, "courses/assessment_form.html", {"form": form, "course": course})


@role_required("admin", "teacher")
def mapping_create(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = MappingForm(request.POST)
        if form.is_valid():
            mapping = form.save(commit=False)
            if mapping.goal.course_id != course.id or mapping.assessment.course_id != course.id:
                form.add_error(None, "目标与考核项必须属于同一课程。")
            else:
                mapping.save()
                return redirect("course_detail", course_id=course.id)
    else:
        form = MappingForm()
        form.fields["goal"].queryset = CourseGoal.objects.filter(course=course)
        form.fields["assessment"].queryset = Assessment.objects.filter(course=course)
    form.fields["goal"].queryset = CourseGoal.objects.filter(course=course)
    form.fields["assessment"].queryset = Assessment.objects.filter(course=course)
    return render(request, "courses/mapping_form.html", {"form": form, "course": course})


@role_required("admin", "teacher")
def mapping_delete(request, mapping_id: int):
    mapping = get_object_or_404(Mapping, pk=mapping_id)
    course_id = mapping.goal.course_id
    mapping.delete()
    return redirect("course_detail", course_id=course_id)

# Create your views here.

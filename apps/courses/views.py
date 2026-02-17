from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.decorators import role_required

from .forms import (
    AssessmentForm,
    CourseForm,
    CourseGoalForm,
    GoalContentMappingForm,
    MappingForm,
    TeachingContentForm,
)
from .models import Assessment, Course, CourseGoal, GoalContentMapping, Mapping, TeachingContent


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
    contents = course.contents.all()
    assessments = course.assessments.all()
    mappings = Mapping.objects.filter(goal__course=course).select_related("goal", "assessment")
    content_mappings = GoalContentMapping.objects.filter(goal__course=course).select_related(
        "goal", "content"
    )

    goal_ids = set(goals.values_list("id", flat=True))
    mapped_goal_ids = set(mappings.values_list("goal_id", flat=True)) | set(
        content_mappings.values_list("goal_id", flat=True)
    )
    unmapped_goals = goals.filter(id__in=goal_ids - mapped_goal_ids)

    return render(
        request,
        "courses/course_detail.html",
        {
            "course": course,
            "goals": goals,
            "contents": contents,
            "assessments": assessments,
            "mappings": mappings,
            "content_mappings": content_mappings,
            "unmapped_goals": unmapped_goals,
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
            if goal.parent and goal.parent.course_id != course.id:
                form.add_error("parent", "支撑目标必须属于同一课程。")
            else:
                goal.save()
                return redirect("course_detail", course_id=course.id)
    else:
        form = CourseGoalForm()
        form.fields["parent"].queryset = CourseGoal.objects.filter(course=course)
    form.fields["parent"].queryset = CourseGoal.objects.filter(course=course)
    return render(request, "courses/goal_form.html", {"form": form, "course": course})


@role_required("admin", "teacher")
def content_create(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = TeachingContentForm(request.POST)
        if form.is_valid():
            content = form.save(commit=False)
            content.course = course
            content.save()
            return redirect("course_detail", course_id=course.id)
    else:
        form = TeachingContentForm()
    return render(request, "courses/content_form.html", {"form": form, "course": course})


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
def content_mapping_create(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = GoalContentMappingForm(request.POST)
        if form.is_valid():
            mapping = form.save(commit=False)
            if mapping.goal.course_id != course.id or mapping.content.course_id != course.id:
                form.add_error(None, "目标与教学内容必须属于同一课程。")
            else:
                mapping.save()
                return redirect("course_detail", course_id=course.id)
    else:
        form = GoalContentMappingForm()
        form.fields["goal"].queryset = CourseGoal.objects.filter(course=course)
        form.fields["content"].queryset = TeachingContent.objects.filter(course=course)
    form.fields["goal"].queryset = CourseGoal.objects.filter(course=course)
    form.fields["content"].queryset = TeachingContent.objects.filter(course=course)
    return render(request, "courses/content_mapping_form.html", {"form": form, "course": course})


@role_required("admin", "teacher")
def mapping_delete(request, mapping_id: int):
    mapping = get_object_or_404(Mapping, pk=mapping_id)
    course_id = mapping.goal.course_id
    mapping.delete()
    return redirect("course_detail", course_id=course_id)


@role_required("admin", "teacher")
def content_mapping_delete(request, mapping_id: int):
    mapping = get_object_or_404(GoalContentMapping, pk=mapping_id)
    course_id = mapping.goal.course_id
    mapping.delete()
    return redirect("course_detail", course_id=course_id)


@role_required("admin", "teacher")
def export_mapping_csv(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f"attachment; filename=course_{course_id}_mapping.csv"

    lines = ["类型,目标编码,目标名称,关联对象,权重"]
    for m in GoalContentMapping.objects.filter(goal__course=course).select_related("goal", "content"):
        lines.append(f"教学内容,{m.goal.code},{m.goal.name},{m.content.title},")
    for m in Mapping.objects.filter(goal__course=course).select_related("goal", "assessment"):
        lines.append(f"考核项,{m.goal.code},{m.goal.name},{m.assessment.name},{m.weight}")

    response.write("\n".join(lines))
    return response

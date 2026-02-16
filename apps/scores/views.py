from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.decorators import role_required
from apps.courses.models import Course

from .importers import ExcelScoreImporter
from .models import Attainment, Student
from .services import calculate_course_attainment


@role_required("admin", "teacher")
def student_list(request):
    students = Student.objects.all().order_by("student_no")
    return render(request, "scores/student_list.html", {"students": students})


@role_required("admin", "teacher")
def student_create(request):
    if request.method == "POST":
        student_no = request.POST.get("student_no", "").strip()
        name = request.POST.get("name", "").strip()
        class_name = request.POST.get("class_name", "").strip()
        if not student_no or not name:
            messages.error(request, "学号与姓名不能为空")
        else:
            Student.objects.get_or_create(
                student_no=student_no, defaults={"name": name, "class_name": class_name}
            )
            return redirect("student_list")
    return render(request, "scores/student_form.html")


@role_required("admin", "teacher")
def score_import(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST" and request.FILES.get("file"):
        f = request.FILES["file"]
        temp_path = f.temporary_file_path() if hasattr(f, "temporary_file_path") else None
        if temp_path is None:
            temp_dir = settings.MEDIA_ROOT / "tmp"
            temp_dir.mkdir(parents=True, exist_ok=True)
            temp_path = temp_dir / f.name
            with open(temp_path, "wb") as out:
                for chunk in f.chunks():
                    out.write(chunk)
        importer = ExcelScoreImporter(course, temp_path)
        try:
            count = importer.import_scores()
            messages.success(request, f"导入成功，共 {count} 条")
        except Exception as exc:
            messages.error(request, f"导入失败：{exc}")
        return redirect("course_detail", course_id=course.id)
    return render(request, "scores/score_import.html", {"course": course})


@role_required("admin", "teacher")
def calculate_attainment(request, course_id: int):
    course = get_object_or_404(Course, pk=course_id)
    calculate_course_attainment(course)
    messages.success(request, "达成度已计算")
    return redirect("course_detail", course_id=course.id)


@role_required("admin", "teacher", "student")
def student_attainment(request, student_id: int):
    student = get_object_or_404(Student, pk=student_id)
    attainments = Attainment.objects.filter(student=student).select_related("goal", "goal__course")
    return render(
        request,
        "scores/student_attainment.html",
        {"student": student, "attainments": attainments},
    )

# Create your views here.

from django.conf import settings
from django.db.models import Avg
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from apps.courses.models import (
    Assessment,
    Course,
    CourseGoal,
    GoalContentMapping,
    Mapping,
    TeachingContent,
)
from apps.improvements.models import ImprovementPlan
from apps.scores.importers import ExcelScoreImporter
from apps.scores.models import Attainment, Student
from apps.scores.services import calculate_course_attainment
from apps.users.models import User

from .serializers import (
    AssessmentSerializer,
    AttainmentSerializer,
    CourseGoalSerializer,
    CourseSerializer,
    GoalContentMappingSerializer,
    ImprovementPlanSerializer,
    MappingSerializer,
    StudentSerializer,
    TeachingContentSerializer,
    UserSerializer,
)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all().order_by("-id")
    serializer_class = UserSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by("-id")
    serializer_class = CourseSerializer

    @action(detail=True, methods=["post"])
    def calculate(self, request, pk=None):
        course = self.get_object()
        calculate_course_attainment(course)
        return Response({"message": "达成度已计算"})

    @action(detail=True, methods=["post"])
    def import_scores(self, request, pk=None):
        course = self.get_object()
        if "file" not in request.FILES:
            return Response({"error": "缺少文件"}, status=status.HTTP_400_BAD_REQUEST)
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
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": "导入成功", "count": count})

    @action(detail=True, methods=["get"])
    def mapping_check(self, request, pk=None):
        course = self.get_object()
        goals = course.goals.all()
        mapped_goal_ids = set(
            Mapping.objects.filter(goal__course=course).values_list("goal_id", flat=True)
        ) | set(
            GoalContentMapping.objects.filter(goal__course=course).values_list("goal_id", flat=True)
        )
        unmapped = goals.exclude(id__in=mapped_goal_ids)
        return Response(
            {
                "unmapped_goals": [
                    {"id": g.id, "code": g.code, "name": g.name} for g in unmapped
                ]
            }
        )

    @action(detail=True, methods=["get"])
    def mapping_export(self, request, pk=None):
        course = self.get_object()
        rows = ["类型,目标编码,目标名称,关联对象,权重"]
        for m in GoalContentMapping.objects.filter(goal__course=course).select_related(
            "goal", "content"
        ):
            rows.append(f"教学内容,{m.goal.code},{m.goal.name},{m.content.title},")
        for m in Mapping.objects.filter(goal__course=course).select_related("goal", "assessment"):
            rows.append(f"考核项,{m.goal.code},{m.goal.name},{m.assessment.name},{m.weight}")
        return Response({"csv": "\n".join(rows)})


class CourseGoalViewSet(viewsets.ModelViewSet):
    queryset = CourseGoal.objects.all().order_by("-id")
    serializer_class = CourseGoalSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        course = self.request.query_params.get("course")
        if course:
            qs = qs.filter(course_id=course)
        return qs


class TeachingContentViewSet(viewsets.ModelViewSet):
    queryset = TeachingContent.objects.all().order_by("-id")
    serializer_class = TeachingContentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        course = self.request.query_params.get("course")
        if course:
            qs = qs.filter(course_id=course)
        return qs


class AssessmentViewSet(viewsets.ModelViewSet):
    queryset = Assessment.objects.all().order_by("-id")
    serializer_class = AssessmentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        course = self.request.query_params.get("course")
        if course:
            qs = qs.filter(course_id=course)
        return qs


class MappingViewSet(viewsets.ModelViewSet):
    queryset = Mapping.objects.all().order_by("-id")
    serializer_class = MappingSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        course = self.request.query_params.get("course")
        if course:
            qs = qs.filter(goal__course_id=course)
        return qs


class GoalContentMappingViewSet(viewsets.ModelViewSet):
    queryset = GoalContentMapping.objects.all().order_by("-id")
    serializer_class = GoalContentMappingSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        course = self.request.query_params.get("course")
        if course:
            qs = qs.filter(goal__course_id=course)
        return qs


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by("student_no")
    serializer_class = StudentSerializer


class AttainmentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Attainment.objects.select_related("goal", "goal__course", "student")
    serializer_class = AttainmentSerializer


class ImprovementPlanViewSet(viewsets.ModelViewSet):
    queryset = ImprovementPlan.objects.select_related("goal", "goal__course").order_by("-id")
    serializer_class = ImprovementPlanSerializer


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    return Response(
        {
            "course_count": Course.objects.count(),
            "goal_count": CourseGoal.objects.count(),
            "assessment_count": Assessment.objects.count(),
            "student_count": Student.objects.count(),
        }
    )


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def course_report(request, course_id: int):
    course = Course.objects.filter(pk=course_id).first()
    if not course:
        return Response({"error": "课程不存在"}, status=status.HTTP_404_NOT_FOUND)
    data = []
    for goal in course.goals.all():
        avg_value = Attainment.objects.filter(goal=goal).aggregate(avg=Avg("value")).get("avg")
        data.append(
            {
                "goal_id": goal.id,
                "goal_code": goal.code,
                "goal_name": goal.name,
                "avg": round(avg_value or 0, 2),
                "threshold": goal.threshold_override or 80,
            }
        )
    return Response({"course": course.name, "data": data})

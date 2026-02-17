from rest_framework import serializers

from apps.courses.models import Assessment, Course, CourseGoal, GoalContentMapping, Mapping, TeachingContent
from apps.improvements.models import ImprovementPlan
from apps.scores.models import Attainment, Student
from apps.users.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "role"]


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "name", "semester", "class_name", "teacher"]


class CourseGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseGoal
        fields = ["id", "course", "code", "name", "goal_type", "parent", "threshold_override"]


class TeachingContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeachingContent
        fields = ["id", "course", "title", "description"]


class AssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assessment
        fields = ["id", "course", "name", "type", "full_score"]


class MappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mapping
        fields = ["id", "goal", "assessment", "weight"]


class GoalContentMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = GoalContentMapping
        fields = ["id", "goal", "content"]


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ["id", "student_no", "name", "class_name"]


class AttainmentSerializer(serializers.ModelSerializer):
    goal_code = serializers.CharField(source="goal.code", read_only=True)
    goal_name = serializers.CharField(source="goal.name", read_only=True)
    course_name = serializers.CharField(source="goal.course.name", read_only=True)

    class Meta:
        model = Attainment
        fields = ["id", "student", "goal", "value", "goal_code", "goal_name", "course_name"]


class ImprovementPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImprovementPlan
        fields = ["id", "goal", "term", "content", "created_at"]

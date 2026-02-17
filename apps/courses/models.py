from django.conf import settings
from django.db import models


class Course(models.Model):
    name = models.CharField(max_length=200)
    semester = models.CharField(max_length=50)
    class_name = models.CharField(max_length=100, blank=True)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="teaching_courses",
    )

    def __str__(self) -> str:
        return f"{self.name} ({self.semester})"


class CourseGoal(models.Model):
    GOAL_CORE = "core"
    GOAL_SUPPORT = "support"
    GOAL_CHOICES = [
        (GOAL_CORE, "核心目标"),
        (GOAL_SUPPORT, "支撑目标"),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="goals")
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    goal_type = models.CharField(max_length=20, choices=GOAL_CHOICES, default=GOAL_CORE)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sub_goals",
    )
    threshold_override = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        unique_together = ("course", "code")

    def __str__(self) -> str:
        return f"{self.course.name}-{self.code}"


class TeachingContent(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="contents")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ("course", "title")

    def __str__(self) -> str:
        return f"{self.course.name}-{self.title}"


class Assessment(models.Model):
    TYPE_PROCESS = "process"
    TYPE_FINAL = "final"
    TYPE_CHOICES = [
        (TYPE_PROCESS, "过程性"),
        (TYPE_FINAL, "终结性"),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assessments")
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    full_score = models.PositiveIntegerField(default=100)

    class Meta:
        unique_together = ("course", "name")

    def __str__(self) -> str:
        return f"{self.course.name}-{self.name}"


class GoalContentMapping(models.Model):
    goal = models.ForeignKey(CourseGoal, on_delete=models.CASCADE, related_name="content_mappings")
    content = models.ForeignKey(TeachingContent, on_delete=models.CASCADE, related_name="goal_mappings")

    class Meta:
        unique_together = ("goal", "content")

    def __str__(self) -> str:
        return f"{self.goal.code}-{self.content.title}"


class Mapping(models.Model):
    goal = models.ForeignKey(CourseGoal, on_delete=models.CASCADE, related_name="mappings")
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="mappings")
    weight = models.DecimalField(max_digits=5, decimal_places=2, help_text="百分比，0-100")

    class Meta:
        unique_together = ("goal", "assessment")

    def __str__(self) -> str:
        return f"{self.goal.code}-{self.assessment.name} ({self.weight}%)"

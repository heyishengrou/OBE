from django.db import models

from apps.courses.models import Assessment, CourseGoal


class Student(models.Model):
    student_no = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=50)
    class_name = models.CharField(max_length=100, blank=True)

    def __str__(self) -> str:
        return f"{self.student_no}-{self.name}"


class Evidence(models.Model):
    file = models.FileField(upload_to="evidence/")
    file_type = models.CharField(max_length=20)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.file.name


class Score(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="scores")
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="scores")
    score = models.DecimalField(max_digits=6, decimal_places=2)
    full_score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    evidence = models.ForeignKey(Evidence, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ("student", "assessment")

    def __str__(self) -> str:
        return f"{self.student}-{self.assessment}"


class Attainment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attainments")
    goal = models.ForeignKey(CourseGoal, on_delete=models.CASCADE, related_name="attainments")
    value = models.DecimalField(max_digits=6, decimal_places=2)
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "goal")

    def __str__(self) -> str:
        return f"{self.student}-{self.goal.code}: {self.value}"

# Create your models here.

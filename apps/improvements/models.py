from django.db import models

from apps.courses.models import CourseGoal


class ImprovementPlan(models.Model):
    goal = models.ForeignKey(CourseGoal, on_delete=models.CASCADE, related_name="improvements")
    term = models.CharField(max_length=50)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.goal}-{self.term}"

# Create your models here.

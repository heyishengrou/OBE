from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = "admin"
    ROLE_TEACHER = "teacher"
    ROLE_STUDENT = "student"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "管理员"),
        (ROLE_TEACHER, "教师"),
        (ROLE_STUDENT, "学生"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_STUDENT,
    )

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"

# Create your models here.

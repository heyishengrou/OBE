from django.contrib import admin

from .models import Attainment, Evidence, Score, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_no", "name", "class_name")


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ("student", "assessment", "score", "full_score")


@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ("file", "file_type", "uploaded_at")


@admin.register(Attainment)
class AttainmentAdmin(admin.ModelAdmin):
    list_display = ("student", "goal", "value", "computed_at")

# Register your models here.

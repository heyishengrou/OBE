from django.contrib import admin

from .models import Assessment, Course, CourseGoal, Mapping


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "semester", "teacher", "class_name")


@admin.register(CourseGoal)
class CourseGoalAdmin(admin.ModelAdmin):
    list_display = ("course", "code", "name", "threshold_override")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("course", "name", "type", "full_score")


@admin.register(Mapping)
class MappingAdmin(admin.ModelAdmin):
    list_display = ("goal", "assessment", "weight")

# Register your models here.

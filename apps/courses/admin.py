from django.contrib import admin

from .models import Assessment, Course, CourseGoal, GoalContentMapping, Mapping, TeachingContent


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "semester", "teacher", "class_name")


@admin.register(CourseGoal)
class CourseGoalAdmin(admin.ModelAdmin):
    list_display = ("course", "code", "name", "goal_type", "parent", "threshold_override")


@admin.register(TeachingContent)
class TeachingContentAdmin(admin.ModelAdmin):
    list_display = ("course", "title")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("course", "name", "type", "full_score")


@admin.register(Mapping)
class MappingAdmin(admin.ModelAdmin):
    list_display = ("goal", "assessment", "weight")


@admin.register(GoalContentMapping)
class GoalContentMappingAdmin(admin.ModelAdmin):
    list_display = ("goal", "content")

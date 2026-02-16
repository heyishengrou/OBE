from django.contrib import admin

from .models import ImprovementPlan


@admin.register(ImprovementPlan)
class ImprovementPlanAdmin(admin.ModelAdmin):
    list_display = ("goal", "term", "created_at")

# Register your models here.

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("角色信息", {"fields": ("role",)}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_active")

# Register your models here.

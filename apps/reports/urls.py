from django.urls import path

from . import views

urlpatterns = [
    path("", views.report_list, name="report_list"),
    path("course/<int:course_id>/", views.course_report, name="course_report"),
]

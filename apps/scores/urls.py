from django.urls import path

from . import views

urlpatterns = [
    path("students/", views.student_list, name="student_list"),
    path("students/create/", views.student_create, name="student_create"),
    path("students/<int:student_id>/attainment/", views.student_attainment, name="student_attainment"),
    path("import/<int:course_id>/", views.score_import, name="score_import"),
    path("calculate/<int:course_id>/", views.calculate_attainment, name="calculate_attainment"),
]

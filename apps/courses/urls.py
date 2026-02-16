from django.urls import path

from . import views

urlpatterns = [
    path("", views.course_list, name="course_list"),
    path("create/", views.course_create, name="course_create"),
    path("<int:course_id>/", views.course_detail, name="course_detail"),
    path("<int:course_id>/goals/create/", views.goal_create, name="goal_create"),
    path("<int:course_id>/assessments/create/", views.assessment_create, name="assessment_create"),
    path("<int:course_id>/mappings/create/", views.mapping_create, name="mapping_create"),
    path("mappings/<int:mapping_id>/delete/", views.mapping_delete, name="mapping_delete"),
]

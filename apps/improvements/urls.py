from django.urls import path

from . import views

urlpatterns = [
    path("", views.improvement_list, name="improvement_list"),
    path("create/", views.improvement_create, name="improvement_create"),
]

from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.user_list, name="user_list"),
    path("create/", views.user_create, name="user_create"),
]

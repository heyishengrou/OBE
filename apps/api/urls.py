from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"users", views.UserViewSet, basename="users")
router.register(r"courses", views.CourseViewSet, basename="courses")
router.register(r"goals", views.CourseGoalViewSet, basename="goals")
router.register(r"contents", views.TeachingContentViewSet, basename="contents")
router.register(r"assessments", views.AssessmentViewSet, basename="assessments")
router.register(r"mappings", views.MappingViewSet, basename="mappings")
router.register(r"content-mappings", views.GoalContentMappingViewSet, basename="content-mappings")
router.register(r"students", views.StudentViewSet, basename="students")
router.register(r"attainments", views.AttainmentViewSet, basename="attainments")
router.register(r"improvements", views.ImprovementPlanViewSet, basename="improvements")

urlpatterns = [
    path("auth/login/", obtain_auth_token, name="api_login"),
    path("dashboard/", views.dashboard_stats, name="api_dashboard"),
    path("reports/course/<int:course_id>/", views.course_report, name="api_course_report"),
    path("", include(router.urls)),
]

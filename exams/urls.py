from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    QuestionViewSet, 
    ExamViewSet, 
    StudentExamViewSet, 
    ResultViewSet,
    custom_login
)

router = DefaultRouter()

# Admin API
router.register(r'admin/questions', QuestionViewSet, basename='admin-question')
router.register(r'admin/exams', ExamViewSet, basename='admin-exam')

# Student API
router.register(r'exam', StudentExamViewSet, basename='student-exam')

# Results API (доступен и админам, и студентам)
router.register(r'results', ResultViewSet, basename='result')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', custom_login, name='api_token_auth'),
]


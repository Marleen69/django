from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate
import random

from .models import Question, Exam, Result, CustomUser
from .serializers import (
    QuestionSerializer,
    ExamSerializer,
    ExamListSerializer,
    ResultSerializer,
    StartExamSerializer,
    SubmitExamSerializer,
    QuestionListSerializer,
    CustomUserSerializer
)
from .permissions import IsAdmin, IsStudent


# ==================== AUTH API ====================

@api_view(['POST'])
@permission_classes([AllowAny])
def custom_login(request):
    """
    Кастомный эндпоинт для входа, который использует CustomUser
    и возвращает информацию о пользователе вместе с токеном
    """
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response(
            {'error': 'Необходимо указать username и password'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Используем authenticate с CustomUser
    user = authenticate(username=username, password=password)
    
    if not user:
        return Response(
            {'error': 'Неверные учетные данные'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Получаем или создаем токен
    token, created = Token.objects.get_or_create(user=user)
    
    # Возвращаем токен и информацию о пользователе
    return Response({
        'token': token.key,
        'user': CustomUserSerializer(user).data
    })


# ==================== ADMIN API ====================

class QuestionViewSet(viewsets.ModelViewSet):
    """CRUD для вопросов (только для ADMIN)"""
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get_queryset(self):
        queryset = Question.objects.all()
        topic = self.request.query_params.get('topic', None)
        if topic:
            queryset = queryset.filter(topic__icontains=topic)
        return queryset


class ExamViewSet(viewsets.ModelViewSet):
    """CRUD для экзаменов (только для ADMIN)"""
    queryset = Exam.objects.all()
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ExamListSerializer
        return ExamSerializer
    
    def get_queryset(self):
        queryset = Exam.objects.all()
        # Админ видит только свои экзамены
        if self.request.user.is_admin():
            queryset = queryset.filter(admin=self.request.user)
        return queryset
    
    def perform_create(self, serializer):
        # Автоматически устанавливаем текущего пользователя как админа
        serializer.save(admin=self.request.user)
    
    @action(detail=True, methods=['get'], url_path='results')
    def get_results(self, request, pk=None):
        """GET /api/admin/exams/{exam_id}/results/ - Получить все результаты экзамена"""
        exam = self.get_object()
        results = Result.objects.filter(exam=exam)
        
        serializer = ResultSerializer(results, many=True)
        return Response({
            'exam': ExamListSerializer(exam).data,
            'results': serializer.data,
            'total': results.count()
        })


# ==================== STUDENT API ====================

class StudentExamViewSet(viewsets.ViewSet):
    """API для студентов"""
    permission_classes = [IsAuthenticated, IsStudent]
    
    @action(detail=True, methods=['post'], url_path='start')
    def start_exam(self, request, pk=None):
        """
        POST /api/exam/start/{exam_id}/
        Начать тест - выбирает случайные вопросы и создает Result
        """
        exam = get_object_or_404(Exam, pk=pk, is_active=True)
        student = request.user
        
        # Проверяем, что экзамен активен
        if not exam.is_active:
            return Response(
                {'error': 'Экзамен неактивен'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Проверяем количество доступных вопросов
        available_questions = exam.questions.all()
        if available_questions.count() < exam.total_questions:
            return Response(
                {'error': f'Недостаточно вопросов в пуле. Доступно: {available_questions.count()}, требуется: {exam.total_questions}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Проверяем, нет ли уже активного результата для этого студента и экзамена
        active_result = Result.objects.filter(
            student=student,
            exam=exam,
            status=Result.Status.IN_PROGRESS
        ).first()
        
        if active_result:
            # Возвращаем существующий активный результат
            questions = Question.objects.filter(
                id__in=active_result.selected_question_ids
            )
            serializer = StartExamSerializer({
                'questions': questions,
                'result_id': active_result.id,
                'exam_title': exam.title,
                'duration_minutes': exam.duration_minutes,
                'total_questions': exam.total_questions
            })
            return Response(serializer.data)
        
        # Выбираем случайные вопросы
        question_ids = list(available_questions.values_list('id', flat=True))
        selected_question_ids = random.sample(question_ids, exam.total_questions)
        selected_questions = Question.objects.filter(id__in=selected_question_ids)
        
        # Создаем Result со статусом IN_PROGRESS
        result = Result.objects.create(
            student=student,
            exam=exam,
            start_time=timezone.now(),
            status=Result.Status.IN_PROGRESS,
            selected_question_ids=selected_question_ids,  # Сохраняем выбранные вопросы
            answers_data={}  # Пока пустой словарь
        )
        
        # Возвращаем вопросы БЕЗ правильных ответов
        serializer = StartExamSerializer({
            'questions': selected_questions,
            'result_id': result.id,
            'exam_title': exam.title,
            'duration_minutes': exam.duration_minutes,
            'total_questions': exam.total_questions
        })
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'], url_path='submit/(?P<result_id>[^/.]+)')
    def submit_exam(self, request, result_id=None):
        """
        POST /api/exam/submit/{result_id}/
        Отправить тест - проверяет время, подсчитывает баллы
        """
        result = get_object_or_404(Result, pk=result_id, student=request.user)
        
        # Проверяем, что результат принадлежит текущему студенту
        if result.student != request.user:
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Проверяем, что тест еще не завершен
        if result.status != Result.Status.IN_PROGRESS:
            return Response(
                {'error': f'Тест уже завершен со статусом: {result.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Валидация входных данных
        submit_serializer = SubmitExamSerializer(data=request.data)
        if not submit_serializer.is_valid():
            return Response(submit_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        answers = submit_serializer.validated_data['answers']
        
        # КРИТИЧЕСКАЯ ЛОГИКА: Проверка времени
        time_remaining = result.calculate_time_remaining()
        if time_remaining == 0:
            # Время истекло
            result.status = Result.Status.TIMED_OUT
            result.end_time = timezone.now()
            result.answers_data = answers
            result.save()
            
            serializer = ResultSerializer(result)
            return Response({
                'message': 'Время истекло',
                'result': serializer.data
            }, status=status.HTTP_200_OK)
        
        # Подсчет баллов
        score = 0
        
        # Получаем все вопросы, которые были выбраны для этого студента
        selected_question_ids = result.selected_question_ids
        questions_dict = {
            q.id: q for q in Question.objects.filter(id__in=selected_question_ids)
        }
        
        # Проверяем каждый ответ студента
        for question_id_str, student_answer in answers.items():
            try:
                question_id = int(question_id_str)
                
                # Проверяем, что вопрос был в списке выбранных
                if question_id not in questions_dict:
                    continue
                
                question = questions_dict[question_id]
                
                # Сравниваем ответ студента с правильным ответом (без учета регистра)
                if question.correct_answer.lower().strip() == student_answer.lower().strip():
                    score += 1
            except (ValueError, KeyError):
                continue
        
        # Сохраняем результат
        result.answers_data = answers
        result.score = score
        result.status = Result.Status.COMPLETED
        result.end_time = timezone.now()
        result.save()
        
        serializer = ResultSerializer(result)
        return Response({
            'message': 'Тест успешно завершен',
            'result': serializer.data
        }, status=status.HTTP_200_OK)


# ==================== ДОПОЛНИТЕЛЬНЫЕ ЭНДПОИНТЫ ====================

class ResultViewSet(viewsets.ReadOnlyModelViewSet):
    """Просмотр результатов (для студентов - только свои, для админов - все)"""
    serializer_class = ResultSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin():
            # Админ видит все результаты
            return Result.objects.all()
        elif user.is_student():
            # Студент видит только свои результаты
            return Result.objects.filter(student=user)
        return Result.objects.none()

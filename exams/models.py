from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator


class CustomUser(AbstractUser):
    """Кастомная модель пользователя с ролями"""
    
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Учитель'
        STUDENT = 'STUDENT', 'Студент'
    
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name='Роль'
    )
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_admin(self):
        return self.role == self.Role.ADMIN
    
    def is_student(self):
        return self.role == self.Role.STUDENT


class Question(models.Model):
    """Модель вопроса"""
    
    text = models.TextField(verbose_name='Текст вопроса')
    correct_answer = models.CharField(max_length=500, verbose_name='Правильный ответ')
    topic = models.CharField(max_length=100, verbose_name='Категория')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Вопрос'
        verbose_name_plural = 'Вопросы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.topic}: {self.text[:50]}..."


class Exam(models.Model):
    """Модель теста/экзамена"""
    
    title = models.CharField(max_length=200, verbose_name='Название')
    admin = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='created_exams',
        limit_choices_to={'role': CustomUser.Role.ADMIN},
        verbose_name='Администратор'
    )
    duration_minutes = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Длительность (минуты)'
    )
    total_questions = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Количество вопросов для студента'
    )
    questions = models.ManyToManyField(
        Question,
        related_name='exams',
        verbose_name='Пул вопросов'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Экзамен'
        verbose_name_plural = 'Экзамены'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_available_questions_count(self):
        """Возвращает количество доступных вопросов"""
        return self.questions.count()


class Result(models.Model):
    """Модель результата прохождения экзамена"""
    
    class Status(models.TextChoices):
        IN_PROGRESS = 'IN_PROGRESS', 'В процессе'
        COMPLETED = 'COMPLETED', 'Завершен'
        TIMED_OUT = 'TIMED_OUT', 'Время истекло'
    
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='results',
        limit_choices_to={'role': CustomUser.Role.STUDENT},
        verbose_name='Студент'
    )
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='results',
        verbose_name='Экзамен'
    )
    start_time = models.DateTimeField(verbose_name='Время начала')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='Время окончания')
    selected_question_ids = models.JSONField(
        default=list,
        verbose_name='ID выбранных вопросов',
        help_text="Список ID вопросов, выбранных для этого студента"
    )
    answers_data = models.JSONField(
        default=dict,
        verbose_name='Ответы студента',
        help_text="Формат: {'question_id': 'ответ студента'}"
    )
    score = models.IntegerField(default=0, verbose_name='Балл')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
        verbose_name='Статус'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Результат'
        verbose_name_plural = 'Результаты'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.title} ({self.status})"
    
    def calculate_time_remaining(self):
        """Вычисляет оставшееся время в секундах"""
        if not self.start_time:
            return 0
        
        from django.utils import timezone
        elapsed = (timezone.now() - self.start_time).total_seconds()
        remaining = (self.exam.duration_minutes * 60) - elapsed
        return max(0, int(remaining))
    
    def is_time_expired(self):
        """Проверяет, истекло ли время"""
        return self.calculate_time_remaining() == 0


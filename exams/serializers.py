from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser, Question, Exam, Result


class CustomUserSerializer(serializers.ModelSerializer):
    """Сериализатор для пользователя"""
    
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role')
        read_only_fields = ('id',)


class QuestionSerializer(serializers.ModelSerializer):
    """Сериализатор для вопроса"""
    
    class Meta:
        model = Question
        fields = ('id', 'text', 'correct_answer', 'topic', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class QuestionListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка вопросов (без правильного ответа)"""
    
    class Meta:
        model = Question
        fields = ('id', 'text', 'topic')
        read_only_fields = ('id',)


class ExamSerializer(serializers.ModelSerializer):
    """Сериализатор для экзамена"""
    admin = CustomUserSerializer(read_only=True)
    admin_id = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.filter(role=CustomUser.Role.ADMIN),
        source='admin',
        write_only=True
    )
    questions = QuestionSerializer(many=True, read_only=True)
    question_ids = serializers.PrimaryKeyRelatedField(
        queryset=Question.objects.all(),
        many=True,
        source='questions',
        write_only=True,
        required=False
    )
    available_questions_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Exam
        fields = (
            'id', 'title', 'admin', 'admin_id', 'duration_minutes',
            'total_questions', 'questions', 'question_ids',
            'is_active', 'available_questions_count',
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'available_questions_count')


class ExamListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка экзаменов"""
    admin = serializers.StringRelatedField()
    
    class Meta:
        model = Exam
        fields = ('id', 'title', 'admin', 'duration_minutes', 'total_questions', 'is_active', 'created_at')


class ResultSerializer(serializers.ModelSerializer):
    """Сериализатор для результата"""
    student = CustomUserSerializer(read_only=True)
    exam = ExamListSerializer(read_only=True)
    
    class Meta:
        model = Result
        fields = (
            'id', 'student', 'exam', 'start_time', 'end_time',
            'answers_data', 'score', 'status', 'created_at'
        )
        read_only_fields = ('id', 'student', 'exam', 'start_time', 'end_time', 'score', 'status', 'created_at')


class StartExamSerializer(serializers.Serializer):
    """Сериализатор для начала экзамена"""
    questions = QuestionListSerializer(many=True, read_only=True)
    result_id = serializers.IntegerField(read_only=True)
    exam_title = serializers.CharField(read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)
    total_questions = serializers.IntegerField(read_only=True)


class SubmitExamSerializer(serializers.Serializer):
    """Сериализатор для отправки ответов"""
    answers = serializers.DictField(
        child=serializers.CharField(),
        help_text="Формат: {'question_id': 'ответ студента'}"
    )
    
    def validate_answers(self, value):
        """Валидация формата answers"""
        if not isinstance(value, dict):
            raise serializers.ValidationError("Answers must be a dictionary")
        
        # Проверяем, что все ключи - это строковые представления чисел
        for key in value.keys():
            try:
                int(key)
            except ValueError:
                raise serializers.ValidationError(f"Question ID '{key}' must be a number")
        
        return value



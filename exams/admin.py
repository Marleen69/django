from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Question, Exam, Result


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Админ-панель для кастомного пользователя"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('role',)}),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Админ-панель для вопросов"""
    list_display = ('id', 'topic', 'text_preview', 'created_at')
    list_filter = ('topic', 'created_at')
    search_fields = ('text', 'topic', 'correct_answer')
    
    def text_preview(self, obj):
        return obj.text[:100] + '...' if len(obj.text) > 100 else obj.text
    text_preview.short_description = 'Текст вопроса'


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    """Админ-панель для экзаменов"""
    list_display = ('title', 'admin', 'duration_minutes', 'total_questions', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at', 'admin')
    search_fields = ('title',)
    filter_horizontal = ('questions',)


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    """Админ-панель для результатов"""
    list_display = ('student', 'exam', 'score', 'status', 'start_time', 'end_time')
    list_filter = ('status', 'exam', 'created_at')
    search_fields = ('student__username', 'exam__title')
    readonly_fields = ('start_time', 'end_time', 'score', 'status', 'selected_question_ids')
    fieldsets = (
        ('Основная информация', {
            'fields': ('student', 'exam', 'status')
        }),
        ('Время', {
            'fields': ('start_time', 'end_time')
        }),
        ('Результаты', {
            'fields': ('selected_question_ids', 'answers_data', 'score')
        }),
    )


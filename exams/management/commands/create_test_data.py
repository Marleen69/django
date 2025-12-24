"""
Команда для создания тестовых данных
Использование: python manage.py create_test_data
"""
from django.core.management.base import BaseCommand
from exams.models import CustomUser, Question, Exam


class Command(BaseCommand):
    help = 'Создает тестовые данные для разработки'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')

        # Создаем админа
        admin, created = CustomUser.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'first_name': 'Админ',
                'last_name': 'Тестовый',
                'role': CustomUser.Role.ADMIN,
                'is_staff': True
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Создан админ: {admin.username} / admin123'))
        else:
            self.stdout.write(self.style.WARNING(f'Админ уже существует: {admin.username}'))

        # Создаем студента
        student, created = CustomUser.objects.get_or_create(
            username='student',
            defaults={
                'email': 'student@example.com',
                'first_name': 'Студент',
                'last_name': 'Тестовый',
                'role': CustomUser.Role.STUDENT
            }
        )
        if created:
            student.set_password('student123')
            student.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Создан студент: {student.username} / student123'))
        else:
            self.stdout.write(self.style.WARNING(f'Студент уже существует: {student.username}'))

        # Создаем вопросы
        questions_data = [
            {'text': 'Сколько будет 2+2?', 'correct_answer': '4', 'topic': 'Математика'},
            {'text': 'Сколько будет 3+3?', 'correct_answer': '6', 'topic': 'Математика'},
            {'text': 'Сколько будет 5+5?', 'correct_answer': '10', 'topic': 'Математика'},
            {'text': 'Сколько будет 7+7?', 'correct_answer': '14', 'topic': 'Математика'},
            {'text': 'Сколько будет 9+9?', 'correct_answer': '18', 'topic': 'Математика'},
            {'text': 'В каком году началась Вторая мировая война?', 'correct_answer': '1939', 'topic': 'История'},
            {'text': 'Столица России?', 'correct_answer': 'Москва', 'topic': 'География'},
            {'text': 'Столица Франции?', 'correct_answer': 'Париж', 'topic': 'География'},
            {'text': 'Кто написал "Войну и мир"?', 'correct_answer': 'Толстой', 'topic': 'Литература'},
            {'text': 'Сколько планет в солнечной системе?', 'correct_answer': '8', 'topic': 'Астрономия'},
        ]

        created_questions = []
        for q_data in questions_data:
            question, created = Question.objects.get_or_create(
                text=q_data['text'],
                defaults={
                    'correct_answer': q_data['correct_answer'],
                    'topic': q_data['topic']
                }
            )
            if created:
                created_questions.append(question)
                self.stdout.write(self.style.SUCCESS(f'✓ Создан вопрос: {question.text[:50]}...'))

        if not created_questions:
            self.stdout.write(self.style.WARNING('Все вопросы уже существуют'))

        # Создаем экзамен
        if created_questions or Question.objects.exists():
            all_questions = Question.objects.all()[:10]  # Берем первые 10 вопросов
            
            exam, created = Exam.objects.get_or_create(
                title='Тестовый экзамен',
                defaults={
                    'admin': admin,
                    'duration_minutes': 60,
                    'total_questions': 5,
                    'is_active': True
                }
            )
            
            if created:
                exam.questions.set(all_questions)
                self.stdout.write(self.style.SUCCESS(f'✓ Создан экзамен: {exam.title}'))
            else:
                self.stdout.write(self.style.WARNING(f'Экзамен уже существует: {exam.title}'))

        self.stdout.write(self.style.SUCCESS('\n✓ Тестовые данные созданы успешно!'))
        self.stdout.write('\nДанные для входа:')
        self.stdout.write('  Админ: admin / admin123')
        self.stdout.write('  Студент: student / student123')



"""
Команда для исправления роли пользователя
Использование: python manage.py fix_user_role username ADMIN
"""
from django.core.management.base import BaseCommand
from exams.models import CustomUser


class Command(BaseCommand):
    help = 'Исправляет роль пользователя'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Имя пользователя')
        parser.add_argument('role', type=str, choices=['ADMIN', 'STUDENT'], help='Роль (ADMIN или STUDENT)')

    def handle(self, *args, **options):
        username = options['username']
        role = options['role']

        try:
            user = CustomUser.objects.get(username=username)
            old_role = user.role
            user.role = role
            user.save()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Роль пользователя {username} изменена с {old_role} на {role}'
                )
            )
        except CustomUser.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'✗ Пользователь {username} не найден')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Ошибка: {str(e)}')
            )



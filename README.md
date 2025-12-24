# Backend - Django REST Framework API

## Установка и настройка

### 1. Создание виртуального окружения

```bash
python -m venv venv
```

### 2. Активация виртуального окружения

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Применение миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Создание суперпользователя

```bash
python manage.py createsuperuser
```

При создании суперпользователя вы сможете выбрать роль (ADMIN или STUDENT).

### 6. Запуск сервера разработки

```bash
python manage.py runserver
```

API будет доступен по адресу: http://localhost:8000

---

## Структура проекта

```
backend/
├── config/              # Настройки Django проекта
│   ├── settings.py      # Основные настройки
│   ├── urls.py          # Главный URL роутер
│   └── ...
├── exams/               # Приложение экзаменов
│   ├── models.py        # Модели данных
│   ├── views.py         # API views
│   ├── serializers.py   # Сериализаторы
│   ├── urls.py          # URL роутинг для API
│   ├── permissions.py   # Кастомные permissions
│   └── admin.py         # Админ-панель
├── manage.py            # Django management script
└── requirements.txt     # Зависимости Python
```

---

## Модели данных

### CustomUser
- Расширение AbstractUser
- Роли: ADMIN (Учитель), STUDENT (Студент)
- Поля: username, email, first_name, last_name, role

### Question
- text: Текст вопроса
- correct_answer: Правильный ответ
- topic: Категория вопроса

### Exam
- title: Название экзамена
- admin: Создатель (ADMIN)
- duration_minutes: Длительность в минутах
- total_questions: Количество вопросов для студента
- questions: Many-to-Many связь с Question (пул вопросов)
- is_active: Активен ли экзамен

### Result
- student: Студент, проходящий экзамен
- exam: Экзамен
- start_time: Время начала
- end_time: Время окончания
- selected_question_ids: ID выбранных вопросов
- answers_data: JSON с ответами студента
- score: Количество правильных ответов
- status: IN_PROGRESS, COMPLETED, TIMED_OUT

---

## API Эндпоинты

Подробная документация доступна в файле `API_DOCUMENTATION.md`.

### Admin API
- `GET/POST /api/admin/questions/` - CRUD для вопросов
- `GET/POST /api/admin/exams/` - CRUD для экзаменов
- `GET /api/admin/exams/{id}/results/` - Результаты экзамена

### Student API
- `POST /api/exam/{exam_id}/start/` - Начать тест
- `POST /api/exam/submit/{result_id}/` - Отправить тест

### Results API
- `GET /api/results/` - Список результатов
- `GET /api/results/{id}/` - Детали результата

---

## Аутентификация

Используется Token Authentication от DRF.

Получить токен:
```
POST /api/auth/login/
{
    "username": "username",
    "password": "password"
}
```

Использовать токен:
```
Authorization: Token your_token_here
```

---

## База данных

По умолчанию используется SQLite (для разработки).

Для использования PostgreSQL раскомментируйте соответствующие настройки в `config/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'okurmen_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## Тестирование

Для тестирования API можно использовать:
- Postman
- curl
- httpie
- Django REST Framework browsable API (http://localhost:8000/api/)

---

## Дополнительные команды

### Создать пользователя через Django shell

```bash
python manage.py shell
```

```python
from exams.models import CustomUser

# Создать админа
admin = CustomUser.objects.create_user(
    username='admin',
    email='admin@example.com',
    password='password',
    role=CustomUser.Role.ADMIN
)

# Создать студента
student = CustomUser.objects.create_user(
    username='student',
    email='student@example.com',
    password='password',
    role=CustomUser.Role.STUDENT
)
```



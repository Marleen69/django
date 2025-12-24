# API Документация

## Аутентификация

Все API эндпоинты защищены токенами. Для получения токена используйте:

```
POST /api/auth/login/
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

Ответ:
```json
{
    "token": "your_auth_token_here"
}
```

Для последующих запросов добавляйте заголовок:
```
Authorization: Token your_auth_token_here
```

---

## Admin API (Только для пользователей с ролью ADMIN)

### 1. CRUD для Question

#### Создать вопрос
```
POST /api/admin/questions/
Authorization: Token {token}
Content-Type: application/json

{
    "text": "Сколько будет 2+2?",
    "correct_answer": "4",
    "topic": "Математика"
}
```

#### Получить список вопросов
```
GET /api/admin/questions/
Authorization: Token {token}
```

Фильтрация по категории:
```
GET /api/admin/questions/?topic=Математика
```

#### Получить вопрос по ID
```
GET /api/admin/questions/{id}/
Authorization: Token {token}
```

#### Обновить вопрос
```
PUT /api/admin/questions/{id}/
Authorization: Token {token}
Content-Type: application/json

{
    "text": "Обновленный текст вопроса",
    "correct_answer": "Новый ответ",
    "topic": "История"
}
```

#### Удалить вопрос
```
DELETE /api/admin/questions/{id}/
Authorization: Token {token}
```

---

### 2. CRUD для Exam

#### Создать экзамен
```
POST /api/admin/exams/
Authorization: Token {token}
Content-Type: application/json

{
    "title": "Экзамен по математике",
    "duration_minutes": 90,
    "total_questions": 10,
    "question_ids": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
}
```

#### Получить список экзаменов
```
GET /api/admin/exams/
Authorization: Token {token}
```

#### Получить экзамен по ID
```
GET /api/admin/exams/{id}/
Authorization: Token {token}
```

#### Обновить экзамен
```
PUT /api/admin/exams/{id}/
Authorization: Token {token}
Content-Type: application/json

{
    "title": "Обновленное название",
    "duration_minutes": 120,
    "total_questions": 15,
    "question_ids": [1, 2, 3],
    "is_active": true
}
```

#### Удалить экзамен
```
DELETE /api/admin/exams/{id}/
Authorization: Token {token}
```

---

### 3. Получить результаты экзамена

```
GET /api/admin/exams/{exam_id}/results/
Authorization: Token {token}
```

Ответ:
```json
{
    "exam": {
        "id": 1,
        "title": "Экзамен по математике",
        ...
    },
    "results": [
        {
            "id": 1,
            "student": {...},
            "exam": {...},
            "start_time": "2024-01-01T10:00:00Z",
            "end_time": "2024-01-01T11:30:00Z",
            "answers_data": {"1": "4", "2": "5"},
            "score": 8,
            "status": "COMPLETED"
        }
    ],
    "total": 1
}
```

---

## Student API (Только для пользователей с ролью STUDENT)

### 1. Начать тест

```
POST /api/exam/{exam_id}/start/
Authorization: Token {token}
```

Ответ:
```json
{
    "questions": [
        {
            "id": 1,
            "text": "Сколько будет 2+2?",
            "topic": "Математика"
        },
        {
            "id": 2,
            "text": "Сколько будет 3+3?",
            "topic": "Математика"
        }
    ],
    "result_id": 1,
    "exam_title": "Экзамен по математике",
    "duration_minutes": 90,
    "total_questions": 10
}
```

**Важно:** Вопросы возвращаются БЕЗ правильных ответов.

---

### 2. Отправить тест

```
POST /api/exam/submit/{result_id}/
Authorization: Token {token}
Content-Type: application/json

{
    "answers": {
        "1": "4",
        "2": "6",
        "3": "8"
    }
}
```

Ответ (успешное завершение):
```json
{
    "message": "Тест успешно завершен",
    "result": {
        "id": 1,
        "student": {...},
        "exam": {...},
        "start_time": "2024-01-01T10:00:00Z",
        "end_time": "2024-01-01T11:30:00Z",
        "answers_data": {"1": "4", "2": "6", "3": "8"},
        "score": 3,
        "status": "COMPLETED"
    }
}
```

Ответ (время истекло):
```json
{
    "message": "Время истекло",
    "result": {
        ...
        "status": "TIMED_OUT"
    }
}
```

**Логика:**
1. Проверяется, не истекло ли время (duration_minutes от start_time)
2. Если время истекло, устанавливается статус `TIMED_OUT`
3. Подсчитываются правильные ответы путем сравнения с `Question.correct_answer`
4. Сохраняются `answers_data`, `score`, `end_time` и устанавливается статус `COMPLETED`

---

## Results API (Доступен всем аутентифицированным пользователям)

### Получить список результатов

Для студентов - только свои результаты.
Для админов - все результаты.

```
GET /api/results/
Authorization: Token {token}
```

### Получить результат по ID

```
GET /api/results/{id}/
Authorization: Token {token}
```

---

## Статусы Result

- `IN_PROGRESS` - Тест начат, но еще не завершен
- `COMPLETED` - Тест успешно завершен
- `TIMED_OUT` - Время истекло

---

## Примеры использования

### Пример 1: Админ создает вопрос и экзамен

```bash
# 1. Войти как админ
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}'

# 2. Создать вопрос
curl -X POST http://localhost:8000/api/admin/questions/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text": "Сколько будет 2+2?", "correct_answer": "4", "topic": "Математика"}'

# 3. Создать экзамен
curl -X POST http://localhost:8000/api/admin/exams/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Тест по математике", "duration_minutes": 60, "total_questions": 5, "question_ids": [1, 2, 3, 4, 5]}'
```

### Пример 2: Студент проходит тест

```bash
# 1. Войти как студент
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "student", "password": "password"}'

# 2. Начать тест
curl -X POST http://localhost:8000/api/exam/1/start/ \
  -H "Authorization: Token STUDENT_TOKEN"

# 3. Отправить ответы
curl -X POST http://localhost:8000/api/exam/submit/1/ \
  -H "Authorization: Token STUDENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"answers": {"1": "4", "2": "6", "3": "8"}}'
```



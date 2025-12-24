# Инструкции по исправлению проблем

## Проблемы и решения

### 1. CORS настроен ✅
CORS уже настроен в `settings.py` для разрешения `http://localhost:3000`.

### 2. Кастомный view для логина ✅
Создан кастомный `custom_login` view, который:
- Использует `CustomUser` модель
- Возвращает токен и информацию о пользователе
- Правильно обрабатывает аутентификацию

### 3. Исправление роли пользователя

**Важно:** Роль должна быть `ADMIN` (заглавными буквами), а не `admin`.

#### Способ 1: Через Django shell

```bash
python manage.py shell
```

```python
from exams.models import CustomUser

# Найти пользователя
user = CustomUser.objects.get(username='Marlen')

# Проверить текущую роль
print(f"Текущая роль: {user.role}")

# Установить правильную роль
user.role = CustomUser.Role.ADMIN  # Используем ADMIN (заглавными)
user.save()

# Проверить
print(f"Новая роль: {user.role}")
```

#### Способ 2: Через команду управления

```bash
python manage.py fix_user_role Marlen ADMIN
```

#### Способ 3: Через админ-панель Django

1. Откройте http://localhost:8000/admin/
2. Войдите как суперпользователь
3. Перейдите в "Пользователи" (Users)
4. Найдите пользователя "Marlen"
5. В поле "Роль" выберите "ADMIN" (не "admin")
6. Сохраните

### 4. Проверка роли в базе данных

Если используете SQLite, можно проверить через SQL:

```bash
python manage.py dbshell
```

```sql
SELECT username, role FROM exams_customuser WHERE username='Marlen';
```

Роль должна быть `ADMIN` (заглавными).

---

## После исправлений

1. Перезапустите Django сервер:
```bash
python manage.py runserver
```

2. Проверьте вход через фронтенд:
   - Откройте http://localhost:3000/login
   - Войдите с учетными данными пользователя Marlen
   - Должно произойти перенаправление на `/admin/dashboard`

---

## Проверка работы

### Тест через curl:

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "Marlen", "password": "your_password"}'
```

Ожидаемый ответ:
```json
{
  "token": "your_token_here",
  "user": {
    "id": 1,
    "username": "Marlen",
    "email": "...",
    "first_name": "...",
    "last_name": "...",
    "role": "ADMIN"
  }
}
```

---

## Возможные проблемы

### Проблема: "Неверные учетные данные"
- Проверьте правильность пароля
- Убедитесь, что пользователь существует

### Проблема: "CORS error"
- Убедитесь, что Django сервер запущен на порту 8000
- Проверьте, что в `settings.py` есть `http://localhost:3000` в `CORS_ALLOWED_ORIGINS`
- Перезапустите Django сервер после изменения настроек

### Проблема: Роль не определяется правильно
- Убедитесь, что роль установлена как `ADMIN` (заглавными), а не `admin`
- Проверьте через Django shell: `CustomUser.objects.get(username='Marlen').role`



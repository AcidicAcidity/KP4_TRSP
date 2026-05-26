# FastAPI KR4 — Контрольная работа №4

---

## Структура проекта

```
fastapi_kr4/
├── app/
│   ├── main.py            # Точка входа FastAPI
│   ├── database.py        # SQLAlchemy engine + сессия
│   ├── models.py          # ORM-модель Product (Задание 9.1)
│   ├── schemas.py         # Pydantic-схемы
│   ├── exceptions.py      # Пользовательские исключения (10.1)
│   └── routers/
│       ├── products.py    # CRUD /products (9.1)
│       ├── custom_errors.py # /check-condition, /items, /users/validate (10.1, 10.2)
│       └── users.py       # In-memory /users (11.1, 11.2)
├── alembic_migrations/    # Alembic (Задание 9.1)
│   └── versions/
│       ├── 0001_create_products.py
│       └── 0002_add_description.py
├── tests/
│   ├── test_task_111_sync.py   # Задание 11.1 — sync TestClient
│   ├── test_task_112_async.py  # Задание 11.2 — async httpx + Faker
│   └── test_task_10_errors.py  # Задания 10.1 / 10.2
├── alembic.ini
├── pytest.ini
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Установка зависимостей и запуск

```bash
# 1. Клонировать репозиторий и перейти в папку
git clone <your-repo-url>
cd fastapi_kr4

# 2. Создать виртуальное окружение
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Скопировать .env.example → .env (если нужно менять DATABASE_URL)
cp .env.example .env

# 5. Запустить приложение
uvicorn app.main:app --reload
```

Swagger UI доступен по адресу: <http://127.0.0.1:8000/docs>

---

## Задание 9.1 — Миграции Alembic

```bash
# Применить все миграции (создаст таблицу products, затем добавит поле description)
alembic upgrade head

# Проверить текущую ревизию
alembic current

# Откатить последнюю миграцию
alembic downgrade -1

# Откатить обе миграции
alembic downgrade base
```

После применения миграций через Swagger или curl можно добавить две тестовые записи:

```bash
curl -X POST http://127.0.0.1:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Widget","price":9.99,"count":100,"description":"A basic widget"}'

curl -X POST http://127.0.0.1:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Gadget","price":49.99,"count":25,"description":"A cool gadget"}'
```

---

## Задание 10.1 — Пользовательская обработка ошибок

```bash
# CustomExceptionA (400) — передать value <= 0
curl "http://127.0.0.1:8000/check-condition?value=0"

# Успех
curl "http://127.0.0.1:8000/check-condition?value=5"

# CustomExceptionB (404) — несуществующий item
curl "http://127.0.0.1:8000/items/999"

# Успех
curl "http://127.0.0.1:8000/items/1"
```

---

## Задание 10.2 — Валидация данных запроса

```bash
# Валидный пользователь
curl -X POST http://127.0.0.1:8000/users/validate \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","age":25,"email":"alice@example.com","password":"secret123"}'

# Ошибка валидации (age <= 18)
curl -X POST http://127.0.0.1:8000/users/validate \
  -H "Content-Type: application/json" \
  -d '{"username":"bob","age":16,"email":"bob@example.com","password":"secret123"}'
```

---

## Задания 11.1 / 11.2 — Тесты

```bash
# Запустить все тесты
pytest -v

# Запустить только синхронные тесты (11.1)
pytest tests/test_task_111_sync.py -v

# Запустить только асинхронные тесты (11.2)
pytest tests/test_task_112_async.py -v

# Запустить тесты на обработку ошибок (10.1 / 10.2)
pytest tests/test_task_10_errors.py -v
```

Все тесты должны завершиться статусом **passed**.

---

## Переменные окружения

| Переменная     | По умолчанию              | Описание        |
| -------------- | ------------------------- | --------------- |
| `DATABASE_URL` | `sqlite:///./products.db` | URL базы данных |

Скопируйте `.env.example` в `.env` и задайте нужные значения.
Файл `.env` добавлен в `.gitignore` и не публикуется в репозитории.

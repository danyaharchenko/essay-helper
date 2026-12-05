# ЭссеМастер — Помощник по написанию сочинений

Прототип веб-приложения для анализа исходных текстов, поиска цитат и формирования черновиков сочинений.

## Запуск приложения

Для запуска сервера с поддержкой базы данных SQLite и статических файлов:

```bash
python3 backend/server.py
```

После этого откройте в браузере:
- **Вход и регистрация:** [http://localhost:8000/auth.html](http://localhost:8000/auth.html)
- **Главный рабочий стол:** [http://localhost:8000/index.html](http://localhost:8000/index.html)

---

## Архитектура бэкенда

- **Сервер:** [backend/server.py](file:///home/kasm-user/Desktop/projects/essayheplerprototipe/backend/server.py) (на базе стандартных модулей Python `http.server`, `sqlite3`, `hashlib` — без необходимости ставить внешние зависимости через pip).
- **База данных:** [backend/database.db](file:///home/kasm-user/Desktop/projects/essayheplerprototipe/backend/database.db) (SQLite).
  - Таблица `users`:
    - `id` (INTEGER PRIMARY KEY)
    - `email` (TEXT UNIQUE)
    - `name` (TEXT)
    - `password_hash` (TEXT, хеширование SHA-256)
    - `created_at` (TIMESTAMP)
  - Таблица `essays`:
    - `id` (INTEGER PRIMARY KEY)
    - `user_id` (INTEGER, внешний ключ к `users`)
    - `content` (TEXT, текст сочинения)
    - `updated_at` (TIMESTAMP)
  - Таблица `saved_texts` (безлимитные сохранения пользователя):
    - `id` (INTEGER PRIMARY KEY)
    - `user_id` (INTEGER, внешний ключ к `users`)
    - `title` (TEXT, название текста)
    - `content` (TEXT, полный текст)
    - `created_at` (TIMESTAMP)
- **API эндпоинты:**
  - `POST /api/register` — регистрация нового пользователя с проверкой дубликатов email.
  - `POST /api/login` — аутентификация пользователя по хешу пароля.
  - `POST /api/essays` — автосохранение сочинения (сохраняет до 5 последних версий на пользователя с интервалом в 1 минуту).
  - `GET /api/essays/latest?user_id=...` — получение последнего сохраненного сочинения для автоматического открытия при входе.
  - `GET /api/essays/history?user_id=...` — получение всех 5 последних автосохранений для восстановления в один клик.
  - `POST /api/saved-texts` — ручное сохранение любого текста в личную библиотеку (без лимита).
  - `GET /api/saved-texts?user_id=...` — получение всех сохраненных пользователем текстов для вставки в один клик.

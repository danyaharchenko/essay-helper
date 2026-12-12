import http.server
import socketserver
import json
import sqlite3
import hashlib
import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from analysis_service import analysis_service

HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "8000"))
BACKEND_DIR = Path(__file__).resolve().parent
BASE_DIR = BACKEND_DIR.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = Path(os.getenv("DATA_DIR", str(BACKEND_DIR / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "database.db"

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Таблица пользователей
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Таблица сочинений (черновиков) - автосохранение с ротацией до 5 штук
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS essays (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)
    # Таблица сохраненных пользователем текстов / сочинений (без лимита)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS saved_texts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

class AppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Раздаем статику из папки frontend
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def _send_json(self, status_code: int, data: dict):
        response_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(response_bytes)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        url_path = urlparse(self.path).path

        if url_path in ("/api/register", "/api/login", "/api/essays", "/api/saved-texts", "/api/analyze"):
            content_length = int(self.headers.get("Content-Length", 0))
            body_data = self.rfile.read(content_length)
            try:
                payload = json.loads(body_data.decode("utf-8")) if body_data else {}
            except Exception:
                self._send_json(400, {"success": False, "error": "Неверный формат JSON"})
                return

            # Анализ текста и поиск аргументов (Ядро / AI Gemini)
            if url_path == "/api/analyze":
                print("\n[API] Получен запрос на /api/analyze...")
                text = payload.get("text", "").strip()
                theme = payload.get("theme", "").strip()
                urls = payload.get("urls", [])
                
                print(f"[API] Тема/запрос: '{theme}', Длина текста: {len(text)}, Ссылок: {len(urls)}")
                if urls:
                    print(f"[API] Ссылки: {urls}")

                # Текст не обязательно должен быть введен вручную, если есть ссылки или пресет
                if not text and not urls:
                    print("[API] Ошибка: не указан текст или ссылки")
                    self._send_json(400, {"success": False, "error": "Необходимо указать текст, запрос или добавить хотя бы одну ссылку"})
                    return
                if not theme:
                    theme = "анализ ключевой идеи и аргументов"

                analysis_result = analysis_service.analyze(text, theme, urls=urls)
                print(f"[API] Результат сформирован. Провайдер: {analysis_result.get('provider')}")
                if "ai_error" in analysis_result:
                    print(f"[API] Внимание! Ошибка AI: {analysis_result.get('ai_error')}")
                self._send_json(200, {
                    "success": True,
                    "data": analysis_result
                })
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # Регистрация
            if url_path == "/api/register":
                email = payload.get("email", "").strip().lower()
                password = payload.get("password", "")
                if not email or not password:
                    conn.close()
                    self._send_json(400, {"success": False, "error": "Email и пароль обязательны"})
                    return

                name = payload.get("name", "").strip() or email.split("@")[0]
                pwd_hash = hash_password(password)

                try:
                    cursor.execute(
                        "INSERT INTO users (email, name, password_hash) VALUES (?, ?, ?)",
                        (email, name, pwd_hash)
                    )
                    conn.commit()
                    user_id = cursor.lastrowid
                    conn.close()
                    self._send_json(201, {
                        "success": True,
                        "message": "Регистрация успешна",
                        "user": {"id": user_id, "email": email, "name": name}
                    })
                except sqlite3.IntegrityError:
                    conn.close()
                    self._send_json(409, {"success": False, "error": "Пользователь с таким email уже существует"})

            # Вход
            elif url_path == "/api/login":
                email = payload.get("email", "").strip().lower()
                password = payload.get("password", "")
                if not email or not password:
                    conn.close()
                    self._send_json(400, {"success": False, "error": "Email и пароль обязательны"})
                    return

                pwd_hash = hash_password(password)
                cursor.execute(
                    "SELECT id, email, name FROM users WHERE email = ? AND password_hash = ?",
                    (email, pwd_hash)
                )
                row = cursor.fetchone()
                conn.close()

                if row:
                    self._send_json(200, {
                        "success": True,
                        "message": "Вход выполнен успешно",
                        "user": {"id": row[0], "email": row[1], "name": row[2]}
                    })
                else:
                    self._send_json(401, {"success": False, "error": "Неверный email или пароль"})

            # Автосохранение черновика (лимит 5 версий)
            elif url_path == "/api/essays":
                user_id = payload.get("user_id")
                content = payload.get("content", "")

                if not user_id:
                    conn.close()
                    self._send_json(400, {"success": False, "error": "user_id обязателен"})
                    return

                cursor.execute(
                    "SELECT id, content FROM essays WHERE user_id = ? ORDER BY id DESC LIMIT 1",
                    (user_id,)
                )
                last_row = cursor.fetchone()

                if last_row and last_row[1] == content:
                    conn.close()
                    self._send_json(200, {
                        "success": True,
                        "message": "Без изменений",
                        "essay_id": last_row[0]
                    })
                    return

                cursor.execute(
                    "INSERT INTO essays (user_id, content, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
                    (user_id, content)
                )
                essay_id = cursor.lastrowid

                # Ограничение 5 автосохранений
                cursor.execute("""
                    DELETE FROM essays 
                    WHERE user_id = ? AND id NOT IN (
                        SELECT id FROM essays 
                        WHERE user_id = ? 
                        ORDER BY id DESC 
                        LIMIT 5
                    )
                """, (user_id, user_id))

                conn.commit()
                conn.close()

                self._send_json(200, {
                    "success": True,
                    "message": "Сохранено",
                    "essay_id": essay_id
                })

            # Ручное сохранение текста / сочинения пользователем (БЕЗ ЛИМИТА)
            elif url_path == "/api/saved-texts":
                user_id = payload.get("user_id")
                content = payload.get("content", "").strip()
                title = payload.get("title", "").strip()

                if not user_id or not content:
                    conn.close()
                    self._send_json(400, {"success": False, "error": "user_id и content обязательны"})
                    return

                if not title:
                    # Первые 40 символов в качестве названия
                    first_line = content.split("\n")[0].strip()
                    title = first_line[:40] + ("..." if len(first_line) > 40 else "") or "Без названия"

                cursor.execute(
                    "INSERT INTO saved_texts (user_id, title, content, created_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
                    (user_id, title, content)
                )
                conn.commit()
                text_id = cursor.lastrowid
                conn.close()

                self._send_json(201, {
                    "success": True,
                    "message": "Текст успешно сохранен",
                    "item": {
                        "id": text_id,
                        "title": title,
                        "content": content
                    }
                })

        else:
            self._send_json(404, {"success": False, "error": "Эндпоинт не найден"})

    def do_GET(self):
        parsed = urlparse(self.path)
        url_path = parsed.path

        # Редирект с /index.html на корень /, чтобы в URL не отображалось index.html
        if url_path == "/index.html":
            target = f"/?{parsed.query}" if parsed.query else "/"
            self.send_response(302)
            self.send_header("Location", target)
            self.end_headers()
            return

        # Healthcheck для проверки работоспособности контейнера
        if url_path == "/api/health":
            self._send_json(200, {"status": "ok"})
            return

        # Получение последнего сохраненного черновика для автовставки
        if url_path == "/api/essays/latest":
            params = parse_qs(parsed.query)
            user_id = params.get("user_id", [None])[0]

            if not user_id:
                self._send_json(400, {"success": False, "error": "Параметр user_id обязателен"})
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, content, updated_at FROM essays WHERE user_id = ? ORDER BY id DESC LIMIT 1",
                (user_id,)
            )
            row = cursor.fetchone()
            conn.close()

            if row:
                self._send_json(200, {
                    "success": True,
                    "essay": {
                        "id": row[0],
                        "content": row[1],
                        "updated_at": row[2]
                    }
                })
            else:
                self._send_json(200, {
                    "success": True,
                    "essay": None
                })
            return

        # Получение всех автосохраненных черновиков (до 5 штук)
        if url_path == "/api/essays/history":
            params = parse_qs(parsed.query)
            user_id = params.get("user_id", [None])[0]

            if not user_id:
                self._send_json(400, {"success": False, "error": "Параметр user_id обязателен"})
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, content, updated_at FROM essays WHERE user_id = ? ORDER BY id DESC LIMIT 5",
                (user_id,)
            )
            rows = cursor.fetchall()
            conn.close()

            items = [
                {
                    "id": r[0],
                    "content": r[1],
                    "updated_at": r[2]
                }
                for r in rows
            ]

            self._send_json(200, {
                "success": True,
                "items": items
            })
            return

        # Получение всех сохраненных пользователем текстов (БЕЗ ЛИМИТА)
        if url_path == "/api/saved-texts":
            params = parse_qs(parsed.query)
            user_id = params.get("user_id", [None])[0]

            if not user_id:
                self._send_json(400, {"success": False, "error": "Параметр user_id обязателен"})
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, content, created_at FROM saved_texts WHERE user_id = ? ORDER BY id DESC",
                (user_id,)
            )
            rows = cursor.fetchall()
            conn.close()

            items = [
                {
                    "id": r[0],
                    "title": r[1],
                    "content": r[2],
                    "created_at": r[3]
                }
                for r in rows
            ]

            self._send_json(200, {
                "success": True,
                "items": items
            })
            return

        super().do_GET()

class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def main():
    init_db()
    print(f"База данных SQLite инициализирована: {DB_PATH}")
    with ReusableTCPServer((HOST, PORT), AppHandler) as httpd:
        print(f"Сервер запущен на http://{HOST}:{PORT}")
        print("Статика отдается из папки frontend. API доступно по /api/health, /api/register, /api/login, /api/essays, /api/saved-texts, /api/analyze")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nОстановка сервера...")
            httpd.server_close()

if __name__ == "__main__":
    main()

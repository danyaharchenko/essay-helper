"""
Модуль сервиса анализа текста (Аналитическое ядро «ЭссеМастер»).
Спроектирован по принципу Provider-интерфейса (Strategy pattern):
1. GeminiAnalysisProvider — обращение к Google Gemini API (gemini-1.5-flash / gemini-2.5-flash).
   Поддерживает безопасное чтение ключа из окружения (.env или переменная GEMINI_API_KEY).
   Автоматически загружает содержимое веб-ссылок, если они переданы в запросе.
2. HeuristicAnalysisProvider — локальный умный эвристический анализ как надежный фоллбэк.
"""

import re
import os
import json
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional

# Попытка прочитать .env файл, если он существует рядом с server.py или в корне проекта
def load_dotenv():
    possible_paths = [
        os.path.join(os.path.dirname(__file__), ".env"),
        os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    ]
    for env_path in possible_paths:
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            key, val = line.split("=", 1)
                            key = key.strip()
                            val = val.strip().strip("'\"")
                            if key and key not in os.environ:
                                os.environ[key] = val
            except Exception:
                pass

load_dotenv()

# Функция извлечения простого текста из HTML по ссылке (без внешних зависимостей)
def fetch_url_content(url: str, max_chars: int = 10000) -> str:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            content_type = response.headers.get("Content-Type", "").lower()
            html = response.read().decode("utf-8", errors="ignore")
            
            # Удаляем теги <script>, <style> и другие нетекстовые элементы
            html = re.sub(r'<(script|style|noscript|header|footer|nav)[^>]*>.*?</\1>', ' ', html, flags=re.DOTALL | re.IGNORECASE)
            # Заменяем теги переноса строк на пробелы/переносы
            html = re.sub(r'<br\s*/?>', '\n', html, flags=re.IGNORECASE)
            html = re.sub(r'</p>', '\n\n', html, flags=re.IGNORECASE)
            html = re.sub(r'</div>', '\n', html, flags=re.IGNORECASE)
            # Удаляем остальные теги
            text = re.sub(r'<[^>]+>', ' ', html)
            # Заменяем html сущности
            text = text.replace("&nbsp;", " ").replace("&quot;", '"').replace("&laquo;", "«").replace("&raquo;", "»").replace("&amp;", "&")
            # Сжимаем лишние пробелы
            text = re.sub(r'[ \t]+', ' ', text)
            text = re.sub(r'\n\s*\n', '\n\n', text).strip()
            
            return text[:max_chars]
    except Exception as e:
        return f"[Не удалось загрузить содержимое по ссылке {url}: {e}]"

# Словарь семантических синонимов и ассоциаций по популярным школьным темам сочинений
THEME_SYNONYMS: Dict[str, List[str]] = {
    "сострадание": [
        "сострадание", "милосердие", "жалость", "сочувствие", "помощь", "помочь",
        "боль", "чуткость", "доброта", "сердечность", "отзывчивость", "страдание",
        "горе", "беда", "поддержка", "спасение", "человечность"
    ],
    "доброта": [
        "добро", "доброта", "добрый", "бескорыстие", "сердечность", "душевность",
        "милосердие", "забота", "теплота", "благородство", "великодушие"
    ],
    "природа": [
        "природа", "пейзаж", "лес", "река", "дерево", "небо", "земля", "птицы",
        "воздух", "закат", "рассвет", "красота", "гармония", "живой мир", "родной край",
        "экология", "беречь"
    ],
    "память": [
        "память", "история", "прошлое", "предки", "война", "подвиг", "ветеран",
        "героизм", "забывать", "помнить", "поколение", "традиция", "след"
    ],
    "война": [
        "война", "бой", "битва", "сражение", "фронт", "окоп", "солдат", "герой",
        "подвиг", "смерть", "мужество", "отвага", "страх", "победа", "потери"
    ],
    "язык": [
        "язык", "слово", "речь", "русский язык", "выразительность", "богатство",
        "классика", "писатель", "грамотность", "литература", "звучание", "фраза"
    ],
    "любовь": [
        "любовь", "чувство", "привязанность", "нежность", "верность", "преданность",
        "сердце", "любимый", "страсть", "забота", "самопожертвование"
    ],
    "дружба": [
        "друг", "дружба", "товарищ", "приятель", "верность", "предательство",
        "взаимовыручка", "поддержка", "доверие", "искренность"
    ],
    "искусство": [
        "искусство", "музыка", "живопись", "картина", "книга", "творец", "мастер",
        "вдохновение", "прекрасное", "культура", "талант", "впечатление"
    ],
    "совесть": [
        "совесть", "стыд", "раскаяние", "честь", "достоинство", "поступок",
        "вина", "честность", "правда", "нравственность", "мораль"
    ]
}

def split_into_sentences(text: str) -> List[str]:
    """Разбивает текст на законченные предложения, сохраняя пунктуацию."""
    if not text:
        return []
    # Регулярка учитывает инициалы, сокращения и многоточия
    sentence_endings = re.compile(r'(?<=[.!?…])\s+(?=[А-ЯA-ZЁ"«])')
    raw_sentences = sentence_endings.split(text.strip())
    sentences = [s.strip() for s in raw_sentences if s.strip()]
    return sentences

class BaseAnalysisProvider:
    """Базовый абстрактный класс для анализаторов текста."""
    def analyze(self, text: str, theme: str) -> Dict[str, Any]:
        raise NotImplementedError


class HeuristicAnalysisProvider(BaseAnalysisProvider):
    """
    Эвристический локальный анализатор:
    - Поиск синонимов и ассоциаций.
    - Оценка релевантности предложений с контекстом (соседние предложения).
    - Формирование нескольких вариантов цитирования (прямая, косвенная, частичная).
    - Конструктор клише и логических связок для сочинений формата ЕГЭ/ОГЭ.
    """

    def _get_keywords(self, theme: str) -> List[str]:
        theme_lower = theme.strip().lower()
        keywords = set()
        
        # Разделим тему на слова
        theme_words = [w for w in re.split(r'[\s,]+', theme_lower) if len(w) > 2]
        keywords.update(theme_words)

        for key, syn_list in THEME_SYNONYMS.items():
            if key in theme_lower or any(w in key for w in theme_words):
                keywords.update(syn_list)

        if not keywords:
            keywords.add(theme_lower)

        return list(keywords)

    def _score_sentence(self, sentence: str, keywords: List[str]) -> int:
        s_lower = sentence.lower()
        score = 0
        for kw in keywords:
            # Поиск вхождения корня / слова
            if kw in s_lower:
                score += 1
                # Бонус за точное слово
                if re.search(rf'\b{re.escape(kw)}', s_lower):
                    score += 2
        return score

    def analyze(self, text: str, theme: str) -> Dict[str, Any]:
        sentences = split_into_sentences(text)
        if not sentences:
            return {
                "theme": theme,
                "found": False,
                "examples": [],
                "link_analysis": "",
                "provider": "heuristic"
            }

        keywords = self._get_keywords(theme)

        # Оцениваем каждое предложение с учетом веса
        scored = []
        for idx, sentence in enumerate(sentences):
            score = self._score_sentence(sentence, keywords)
            if score > 0:
                scored.append((idx, score, sentence))

        # Сортируем по релевантности
        scored.sort(key=lambda x: x[1], reverse=True)

        examples = []
        # Выбираем до двух наилучших фрагментов с захватом контекста
        used_indices = set()
        for idx, score, sentence in scored:
            if idx in used_indices:
                continue

            # Захват контекста: берем текущее и при необходимости предыдущее/следующее
            context_start = max(0, idx - 1 if idx > 0 and (idx - 1) not in used_indices else idx)
            context_end = min(len(sentences), idx + 2)
            context_fragment = " ".join(sentences[context_start:context_end])
            
            for i in range(context_start, context_end):
                used_indices.add(i)

            # Генерация цитат
            clean_quote = sentence.strip('«»"\' ')
            direct_quote = f'Автор пишет: «{clean_quote}»'
            indirect_quote = f'По словам автора, {clean_quote[0].lower() + clean_quote[1:] if len(clean_quote) > 1 else clean_quote}'
            
            # Частичное цитирование (первая выразительная половина)
            words = clean_quote.split()
            short_quote = " ".join(words[:min(7, len(words))]) + ("..." if len(words) > 7 else "")
            partial_quote = f'Обращая внимание на то, что «{short_quote}», писатель подчеркивает важную мысль.'

            # Конструктор микровыводов / пояснений
            interpretation_options = [
                f'Этот пример наглядно иллюстрирует проблему «{theme}» и показывает, насколько значимы внутренние мотивы человека.',
                f'Этой деталью автор подчеркивает, что проявление «{theme}» играет решающую роль в жизни каждого из нас.',
                f'Цитата свидетельствует о глубоких переживаниях героев и раскрывает авторское видение проблемы «{theme}».'
            ]

            examples.append({
                "original_sentence": sentence,
                "context": context_fragment,
                "quotes": {
                    "direct": direct_quote,
                    "indirect": indirect_quote,
                    "partial": partial_quote,
                    "raw": clean_quote
                },
                "interpretations": interpretation_options,
                "score": score
            })

            if len(examples) >= 2:
                break

        # Если совпадений по ключевым словам не найдено, берем первые осмысленные предложения
        if not examples and sentences:
            first_sent = sentences[0]
            clean = first_sent.strip('«»"\' ')
            examples.append({
                "original_sentence": first_sent,
                "context": first_sent,
                "quotes": {
                    "direct": f'Автор отмечает: «{clean}»',
                    "indirect": f'Автор обращает внимание на то, что {clean[0].lower() + clean[1:] if len(clean) > 1 else clean}',
                    "partial": f'Утверждая, что «{clean[:60]}...», писатель заставляет читателя задуматься.',
                    "raw": clean
                },
                "interpretations": [
                    f'Данный фрагмент помогает осмыслить тему «{theme}» и подводит к пониманию позиции автора.'
                ],
                "score": 0
            })

        # Связка между двумя примерами-иллюстрациями (для сочинения ЕГЭ)
        link_analysis = ""
        if len(examples) >= 2:
            link_analysis = (
                f"Оба примера-иллюстрации, дополняя друг друга, позволяют глубже раскрыть проблему «{theme}» "
                f"и показывают, как различные стороны характера или событий ведут к общему выводу."
            )
        elif len(examples) == 1:
            link_analysis = f"Данный пример служит прочной основой для аргументации тезиса по теме «{theme}»."

        return {
            "theme": theme,
            "found": len(examples) > 0,
            "keywords_used": keywords[:8],
            "examples": examples,
            "link_analysis": link_analysis,
            "provider": "heuristic"
        }


class GeminiAnalysisProvider(BaseAnalysisProvider):
    """
    Интеграция с Google Gemini API.
    Работает через стандартный модуль urllib (без необходимости устанавливать pip-пакеты).
    Поддерживает gemini-2.5-flash / gemini-1.5-flash.
    """
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.model_name = os.environ.get("GEMINI_MODEL", model_name)

    def analyze(self, text: str, theme: str, urls: Optional[List[str]] = None) -> Dict[str, Any]:
        # Перезагружаем переменные на случай, если .env был обновлен без перезапуска
        load_dotenv()
        key = self.api_key or os.environ.get("GEMINI_API_KEY", "")
        self.model_name = os.environ.get("GEMINI_MODEL", self.model_name)
        if not key:
            fallback = HeuristicAnalysisProvider()
            result = fallback.analyze(text, theme)
            result["provider"] = "heuristic_fallback"
            result["ai_note"] = "API-ключ Gemini не найден в .env или настройках сервера. Использован встроенный эвристический анализ."
            return result

        # Если переданы ссылки на тексты, выкачиваем их контент
        external_content = []
        if urls:
            for url in urls:
                url_clean = url.strip()
                if url_clean.startswith("http://") or url_clean.startswith("https://"):
                    fetched = fetch_url_content(url_clean)
                    external_content.append(f"--- Контент по ссылке {url_clean} ---\n{fetched}\n--- Конец контента по ссылке ---")

        full_source = text
        if external_content:
            full_source += "\n\nДополнительные материалы из внешних ссылок:\n" + "\n\n".join(external_content)

        prompt = f"""Ты — эксперт-методист по проверке и написанию школьных сочинений (ЕГЭ / ОГЭ / итоговое сочинение) и помощник по глубокому анализу текста.
Пользователь передал исходный текст (и, возможно, внешние источники по ссылкам) и запрос/тему.

ЗАПРОС / ТЕМА:
{theme}

ИСХОДНЫЙ ТЕКСТ:
{full_source}

ТВОЯ ЗАДАЧА:
1. Выделить в тексте до двух наиболее ярких примеров-иллюстраций, раскрывающих указанную тему/запрос.
2. Для каждого примера сформировать:
   - context: небольшой фрагмент исходного текста вокруг примера, чтобы понимать ситуацию.
   - quotes: словарь с вариантами цитирования:
       * "direct": цитата в формате прямой речи (например: Автор пишет: «...»)
       * "indirect": цитата в формате косвенной речи (например: Автор указывает на то, что ...)
       * "partial": частичное гармоничное цитирование (например: Обращая внимание на «...», автор ...)
       * "raw": сама точная фраза/цитата из текста без кавычек.
   - interpretations: список из 2-3 убедительных пояснений/микровыводов к этой цитате (пояснение значения примера для раскрытия проблемы/запроса).
3. Сформировать link_analysis: логическую связь между примерами (как они дополняют или противопоставляют друг друга) и общий аналитический ответ на запрос.

Ответь ИСКЛЮЧИТЕЛЬНО валидным JSON-объектом следующей структуры (без лишнего текста, без оберток вроде ```json ... ```):
{{
  "theme": "{theme}",
  "found": true,
  "summary": "Краткое общее резюме или ответ ИИ на запрос",
  "examples": [
    {{
      "context": "контекст первого примера...",
      "quotes": {{
        "direct": "...",
        "indirect": "...",
        "partial": "...",
        "raw": "..."
      }},
      "interpretations": [
        "пояснение 1...",
        "пояснение 2..."
      ]
    }}
  ],
  "link_analysis": "Связка между примерами и итоговый вывод..."
}}
"""
        # Endpoint для Gemini API
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={key}"

        request_body = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.3,
                "responseMimeType": "application/json"
            }
        }

        try:
            req_data = json.dumps(request_body).encode("utf-8")
            req = urllib.request.Request(
                endpoint,
                data=req_data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=30) as resp:
                resp_json = json.loads(resp.read().decode("utf-8"))

            candidates = resp_json.get("candidates", [])
            if not candidates:
                raise ValueError("Gemini вернул пустой список кандидатов.")

            content_parts = candidates[0].get("content", {}).get("parts", [])
            if not content_parts:
                raise ValueError("Пустой ответ от модели Gemini.")

            raw_text = content_parts[0].get("text", "").strip()
            # Очистка markdown блоков json, если модель их добавила
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\n?", "", raw_text)
                raw_text = re.sub(r"\n?```$", "", raw_text).strip()

            parsed_data = json.loads(raw_text)
            parsed_data["provider"] = "gemini"
            parsed_data["model"] = self.model_name
            return parsed_data

        except Exception as e:
            error_details = str(e)
            if isinstance(e, urllib.error.HTTPError):
                try:
                    err_body = e.read().decode("utf-8", errors="ignore")
                    error_details += f" — Детали от API: {err_body}"
                except Exception:
                    pass
            print(f"[Gemini Error] Ошибка запроса к модели '{self.model_name}': {error_details}")

            # При ошибке запроса к Gemini делаем прозрачный откат к эвристическому анализатору, но передаем детали ошибки
            fallback = HeuristicAnalysisProvider()
            result = fallback.analyze(text, theme)
            result["provider"] = "heuristic_fallback"
            result["ai_error"] = error_details
            result["ai_note"] = f"Модель Gemini ('{self.model_name}') вернула ошибку: {error_details}. Использован локальный анализ."
            return result


class AnalysisService:
    """Единая точка входа для анализа сочинений в приложении."""
    def __init__(self, provider: Optional[BaseAnalysisProvider] = None):
        # По умолчанию используем Gemini с фоллбэком
        self.provider = provider or GeminiAnalysisProvider()

    def set_provider(self, provider: BaseAnalysisProvider):
        self.provider = provider

    def analyze(self, text: str, theme: str, urls: Optional[List[str]] = None) -> Dict[str, Any]:
        if isinstance(self.provider, GeminiAnalysisProvider):
            return self.provider.analyze(text, theme, urls=urls)
        return self.provider.analyze(text, theme)

# Синглтон сервиса для импорта в API
analysis_service = AnalysisService()

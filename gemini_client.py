import os
import re
from groq import Groq
from duckduckgo_search import DDGS

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            return None
        _client = Groq(api_key=api_key)
    return _client


def search_web(query):
    """Ищет запрос в DuckDuckGo и возвращает топ-3 результата."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return None
        snippets = []
        for r in results:
            title = r.get('title', '')
            body  = r.get('body', '')[:250]
            if title and body:
                snippets.append(f"• {title}: {body}")
        return '\n'.join(snippets) if snippets else None
    except Exception:
        return None


def gemini_analyze(text):
    """
    Анализирует утверждение через Groq с поиском в интернете.
    Возвращает словарь {'score': int, 'text': str} или None.
    """
    client = get_client()
    if client is None:
        return None

    search_results = search_web(text[:150])

    if search_results:
        context = f"Результаты поиска (используй только если они относятся к теме):\n{search_results}"
    else:
        context = "Поиск не дал результатов."

    prompt = f"""Ты эксперт по проверке фактов с обширными знаниями о мировых событиях.

Утверждение для проверки: «{text}»

{context}

ПРАВИЛА:
- Если результаты поиска не по теме — полностью игнорируй их.
- Используй свои знания как главный источник.
- Для известных фактов (смерть публичных людей, исторические даты, биографии) — доверяй своим знаниям.
- Проверь: живы ли упомянутые люди, верны ли даты, логично ли событие.

Ответь СТРОГО в этом формате (две строки, ничего лишнего):
ОЦЕНКА: [число 0-100]
АНАЛИЗ: [3-4 предложения на русском языке с конкретными фактами]"""

    try:
        response = _client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=512,
            temperature=0.1,
        )
        content = response.choices[0].message.content

        score_match = re.search(r'ОЦЕНКА:\s*(\d+)', content)
        ai_score = int(score_match.group(1)) if score_match else None

        text_match = re.search(r'АНАЛИЗ:\s*(.+)', content, re.DOTALL)
        ai_text = text_match.group(1).strip() if text_match else content

        return {'score': ai_score, 'text': ai_text}
    except Exception as e:
        return {'score': None, 'text': f"Ошибка AI: {str(e)}"}

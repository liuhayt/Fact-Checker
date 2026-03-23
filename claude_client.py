import os
import anthropic

# Клиент читает API-ключ из переменной окружения ANTHROPIC_API_KEY
_client = None


def get_client():
    """Возвращает клиент Anthropic, если задан API-ключ."""
    global _client
    if _client is None:
        api_key = os.environ.get('ANTHROPIC_API_KEY')
        if not api_key:
            return None
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def claude_analyze(text):
    """
    Отправляет утверждение в Claude и получает развёрнутый анализ достоверности.
    Возвращает строку с анализом, или None если API-ключ не задан.
    """
    client = get_client()
    if client is None:
        return None

    prompt = f"""Ты эксперт по медиаграмотности и проверке фактов. Проанализируй следующее утверждение на русском языке.

Утверждение: «{text}»

Дай краткий анализ (3–5 предложений) по следующим пунктам:
1. Есть ли в тексте признаки манипуляции или дезинформации?
2. Насколько конкретны факты — есть ли имена, даты, источники?
3. Какой общий вывод о достоверности?

Отвечай строго на русском языке. Будь объективен и конкретен."""

    try:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=512,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    except Exception as e:
        return f"Ошибка при обращении к Claude API: {str(e)}"

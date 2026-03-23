from flask import Flask, render_template, request, redirect, url_for
from config import SECRET_KEY, DEBUG
from models import init_db, save_check, get_all_checks, get_check_by_id
from analyzer import analyze
from gemini_client import gemini_analyze

app = Flask(__name__)
app.secret_key = SECRET_KEY


def get_verdict_from_score(score):
    if score >= 70:
        return 'достоверно'
    elif score >= 40:
        return 'сомнительно'
    return 'недостоверно'


@app.route('/', methods=['GET'])
def index():
    """Главная страница с формой ввода."""
    return render_template('index.html')


@app.route('/check', methods=['POST'])
def check():
    """Принимает текст, запускает анализ, сохраняет и показывает результат."""
    text = request.form.get('text', '').strip()

    if not text:
        return redirect(url_for('index'))

    # NLP-анализ (для сущностей, тональности и маркеров)
    result = analyze(text)

    # Оценка полностью от AI
    ai_result = gemini_analyze(text)
    if ai_result and ai_result.get('score') is not None:
        result['score'] = max(0, min(100, ai_result['score']))
        result['verdict'] = get_verdict_from_score(result['score'])
    result['claude_analysis'] = ai_result['text'] if ai_result else None

    # Сохраняем в базу данных
    save_check(
        text=result['text'],
        score=result['score'],
        verdict=result['verdict'],
        entities=result['entities'],
        markers=result['markers'],
        sentiment=result['sentiment']
    )

    return render_template('result.html', result=result)


@app.route('/history')
def history():
    """Страница истории всех проверок."""
    checks = get_all_checks()
    return render_template('history.html', checks=checks)


@app.route('/history/<int:check_id>')
def history_detail(check_id):
    """Подробный результат конкретной проверки из истории."""
    item = get_check_by_id(check_id)
    if item is None:
        return redirect(url_for('history'))
    return render_template('result.html', result=item)


@app.route('/about')
def about():
    """Страница с описанием системы."""
    return render_template('about.html')


if __name__ == '__main__':
    import os
    init_db()
    port = int(os.environ.get('PORT', 5000))
    print(f"Fact-Checker запущен: http://127.0.0.1:{port}")
    app.run(debug=DEBUG, host='0.0.0.0', port=port)

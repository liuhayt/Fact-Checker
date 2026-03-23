import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH


def get_connection():
    """Создаёт и возвращает соединение с базой данных."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # строки как словари
    return conn


def init_db():
    """Создаёт таблицы, если они ещё не существуют."""
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS checks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            text        TEXT NOT NULL,
            score       INTEGER NOT NULL,
            verdict     TEXT NOT NULL,
            entities    TEXT,
            markers     TEXT,
            sentiment   TEXT,
            created_at  TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def save_check(text, score, verdict, entities, markers, sentiment):
    """Сохраняет результат проверки в базу данных."""
    conn = get_connection()
    conn.execute(
        '''INSERT INTO checks (text, score, verdict, entities, markers, sentiment, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (
            text,
            score,
            verdict,
            json.dumps(entities, ensure_ascii=False),
            json.dumps(markers, ensure_ascii=False),
            sentiment,
            datetime.now().strftime('%d.%m.%Y %H:%M')
        )
    )
    conn.commit()
    conn.close()


def get_all_checks():
    """Возвращает все проверки из истории (новые сначала)."""
    conn = get_connection()
    rows = conn.execute(
        'SELECT * FROM checks ORDER BY id DESC'
    ).fetchall()
    conn.close()

    result = []
    for row in rows:
        item = dict(row)
        item['entities'] = json.loads(item['entities'])
        item['markers']  = json.loads(item['markers'])
        result.append(item)
    return result


def get_check_by_id(check_id):
    """Возвращает одну проверку по ID."""
    conn = get_connection()
    row = conn.execute(
        'SELECT * FROM checks WHERE id = ?', (check_id,)
    ).fetchone()
    conn.close()

    if row is None:
        return None

    item = dict(row)
    item['entities'] = json.loads(item['entities'])
    item['markers']  = json.loads(item['markers'])
    return item

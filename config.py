import os

# Базовая директория проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Настройки Flask
SECRET_KEY = 'fact-checker-secret-key-2024'
DEBUG = True

# База данных
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'fact_checker.db')

# Путь к словарю маркеров
MARKERS_PATH = os.path.join(BASE_DIR, 'data', 'markers.json')

# Пороговые значения для оценки достоверности
SCORE_GREEN = 70   # выше 70% — достоверно (зелёный)
SCORE_YELLOW = 40  # 40–70% — сомнительно (жёлтый)
                   # ниже 40% — недостоверно (красный)

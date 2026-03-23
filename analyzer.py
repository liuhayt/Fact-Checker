import json
import re
import pymorphy3
from natasha import (
    Segmenter,
    NewsEmbedding, NewsMorphTagger, NewsSyntaxParser, NewsNERTagger,
    Doc
)
from config import MARKERS_PATH, SCORE_GREEN, SCORE_YELLOW

# --- Инициализация инструментов Natasha ---
# MorphVocab не используется — pymorphy2 несовместим с Python 3.13
segmenter = Segmenter()
emb       = NewsEmbedding()
morph_tagger  = NewsMorphTagger(emb)
syntax_parser = NewsSyntaxParser(emb)
ner_tagger    = NewsNERTagger(emb)

# Морфологический анализатор
morph = pymorphy3.MorphAnalyzer()

# Загрузка словаря маркеров
with open(MARKERS_PATH, encoding='utf-8') as f:
    MARKERS = json.load(f)

# Словари тональности (простые русские слова)
POSITIVE_WORDS = {
    'хороший', 'отличный', 'замечательный', 'позитивный', 'успешный',
    'победа', 'достижение', 'польза', 'безопасный', 'надёжный',
    'улучшение', 'рост', 'прогресс', 'развитие', 'поддержка'
}
NEGATIVE_WORDS = {
    'плохой', 'ужасный', 'опасный', 'вредный', 'негативный',
    'провал', 'поражение', 'ущерб', 'угроза', 'катастрофа',
    'кризис', 'проблема', 'скандал', 'обман', 'ложь', 'смерть'
}


def extract_entities(text):
    """Извлекает именованные сущности: персоны, места, организации, даты."""
    doc = Doc(text)
    doc.segment(segmenter)
    doc.tag_morph(morph_tagger)
    doc.parse_syntax(syntax_parser)
    doc.tag_ner(ner_tagger)

    entities = {'persons': [], 'locations': [], 'organizations': [], 'dates': [], 'money': []}

    # Сущности NER (персоны, локации, организации)
    for span in doc.spans:
        label = span.type
        value = span.text
        if label == 'PER' and value not in entities['persons']:
            entities['persons'].append(value)
        elif label == 'LOC' and value not in entities['locations']:
            entities['locations'].append(value)
        elif label == 'ORG' and value not in entities['organizations']:
            entities['organizations'].append(value)

    # Числа из текста (простой regex — извлечение чисел)
    numbers = re.findall(r'\b\d[\d\s]*(?:млн|млрд|тыс|руб|рублей|долларов|евро)?\b', text)
    for num in numbers[:5]:
        entities['money'].append(num.strip())

    return entities


def lemmatize_text(text):
    """Лемматизирует текст — приводит слова к начальной форме."""
    words = re.findall(r'[а-яёА-ЯЁ]+', text.lower())
    lemmas = []
    pos_tags = []
    for word in words:
        parsed = morph.parse(word)[0]
        lemmas.append(parsed.normal_form)
        pos_tags.append(str(parsed.tag.POS))
    return lemmas, pos_tags


def detect_sentiment(lemmas):
    """Определяет тональность текста по словарю."""
    pos_count = sum(1 for w in lemmas if w in POSITIVE_WORDS)
    neg_count = sum(1 for w in lemmas if w in NEGATIVE_WORDS)

    if pos_count > neg_count:
        return 'позитивная', pos_count, neg_count
    elif neg_count > pos_count:
        return 'негативная', pos_count, neg_count
    else:
        return 'нейтральная', pos_count, neg_count


def detect_markers(text):
    """Ищет маркеры недостоверности в тексте."""
    text_lower = text.lower()
    found = {}

    for category, data in MARKERS.items():
        hits = []
        for pattern in data['patterns']:
            if pattern in text_lower:
                hits.append(pattern)
        if hits:
            found[category] = {
                'description': data['description'],
                'found': hits
            }

    return found


def calculate_score(entities, found_markers, sentiment):
    """
    Считает итоговую оценку достоверности (0–100).

    Логика:
    - Базовый балл: 80
    - Каждая категория маркеров снижает балл
    - Наличие сущностей (имена, даты) немного повышает балл
    - Негативная тональность при большом числе маркеров снижает балл
    """
    score = 80

    # Штраф за каждую категорию маркеров
    marker_penalty = {
        'clickbait': 20,
        'manipulation': 25,
        'unverified_sources': 10,
        'emotional_amplifiers': 10,
        'absolute_statements': 5
    }
    for category in found_markers:
        score -= marker_penalty.get(category, 10)

    # Бонус за конкретные сущности
    total_entities = (
        len(entities.get('persons', [])) +
        len(entities.get('locations', [])) +
        len(entities.get('organizations', [])) +
        len(entities.get('dates', []))
    )
    score += min(total_entities * 2, 15)  # не более +15

    # Штраф за негативную тональность + маркеры
    if sentiment == 'негативная' and len(found_markers) >= 2:
        score -= 5

    return max(0, min(100, score))  # зажимаем в [0, 100]


def get_verdict(score):
    """Возвращает текстовый вердикт по числовой оценке."""
    if score >= SCORE_GREEN:
        return 'достоверно'
    elif score >= SCORE_YELLOW:
        return 'сомнительно'
    else:
        return 'недостоверно'


def analyze(text):
    """
    Главная функция анализа. Принимает текст, возвращает словарь с результатами.
    """
    # 1. Извлечение сущностей
    entities = extract_entities(text)

    # 2. Морфологический анализ
    lemmas, pos_tags = lemmatize_text(text)

    # 3. Тональность
    sentiment, pos_count, neg_count = detect_sentiment(lemmas)

    # 4. Маркеры недостоверности
    found_markers = detect_markers(text)

    # 5. Итоговый балл
    score = calculate_score(entities, found_markers, sentiment)
    verdict = get_verdict(score)

    return {
        'text': text,
        'score': score,
        'verdict': verdict,
        'entities': entities,
        'markers': found_markers,
        'sentiment': sentiment,
        'pos_count': pos_count,
        'neg_count': neg_count,
        'lemmas_sample': lemmas[:10],  # первые 10 лемм для отображения
    }

"""
Допоміжні функції та утиліти.
"""
from typing import Optional
from pathlib import Path
import json
from datetime import datetime

import config
from services.logger import get_logger

logger = get_logger()


def validate_review(title: str, body: str, rating: int) -> tuple[bool, Optional[str]]:
    """
    Валідує рецензію.
    Повертає (is_valid, error_message).
    """
    if not title or len(title.strip()) < config.MIN_REVIEW_TITLE_LENGTH:
        return False, f"Заголовок має містити мінімум {config.MIN_REVIEW_TITLE_LENGTH} символи"
    
    if len(title) > config.MAX_REVIEW_TITLE_LENGTH:
        return False, f"Заголовок не може перевищувати {config.MAX_REVIEW_TITLE_LENGTH} символів"
    
    if not body or len(body.strip()) < config.MIN_REVIEW_BODY_LENGTH:
        return False, f"Текст рецензії має містити мінімум {config.MIN_REVIEW_BODY_LENGTH} символів"
    
    if len(body) > config.MAX_REVIEW_BODY_LENGTH:
        return False, f"Текст рецензії не може перевищувати {config.MAX_REVIEW_BODY_LENGTH} символів"
    
    if not isinstance(rating, int) or rating < config.MIN_RATING or rating > config.MAX_RATING:
        return False, f"Рейтинг має бути від {config.MIN_RATING} до {config.MAX_RATING}"
    
    return True, None


def export_reviews_to_file(reviews_json: str) -> Optional[Path]:
    """
    Експортує рецензії у JSON файл.
    Повертає шлях до файлу або None у разі помилки.
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reviews_export_{timestamp}.json"
        filepath = config.EXPORT_DIR / filename
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(reviews_json)
        
        logger.info(f"Рецензії експортовано у файл: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Помилка експорту рецензій: {e}")
        return None


def format_rating(rating: Optional[str]) -> str:
    """Форматує рейтинг для відображення."""
    if not rating:
        return "N/A"
    try:
        rating_float = float(rating)
        return f"{rating_float:.1f}"
    except:
        return str(rating)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Обрізає текст до максимальної довжини."""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


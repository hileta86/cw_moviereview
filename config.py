"""
Конфігураційний файл для Movie Reviews застосунку.
Містить налаштування API, БД та UI.
"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Завантажуємо змінні середовища з .env файлу ПЕРЕД читанням конфігурації
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Шляхи
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "movie_reviews.db"
LOG_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"
EXPORT_DIR = BASE_DIR / "exports"

# Створюємо необхідні директорії
for directory in [DB_PATH.parent, LOG_DIR, ASSETS_DIR, EXPORT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API налаштування
# Використовуємо OMDb API (безкоштовний, потребує API ключ)
# Альтернатива: TMDB API
API_PROVIDER = os.getenv("API_PROVIDER", "omdb")  # "omdb" або "tmdb"

# OMDb API
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")
OMDB_BASE_URL = "http://www.omdbapi.com/"

# TMDB API (якщо використовувати)
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
TMDB_BASE_URL = "https://api.themoviedb.org/3/"

# Налаштування запитів
REQUEST_TIMEOUT = 10  # секунд
MAX_RETRIES = 3

# База даних
DB_CACHE_TTL = 7 * 24 * 60 * 60  # 7 днів у секундах

# UI налаштування
DEFAULT_THEME = "Light"  # "Light" або "Dark"
ITEMS_PER_PAGE = 20

# Валідація рецензій
MIN_REVIEW_TITLE_LENGTH = 3
MAX_REVIEW_TITLE_LENGTH = 100
MIN_REVIEW_BODY_LENGTH = 10
MAX_REVIEW_BODY_LENGTH = 5000
MIN_RATING = 1
MAX_RATING = 10

# Логування
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOG_DIR / "app.log"
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# Демо режим (якщо API недоступне)
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

def get_api_key() -> Optional[str]:
    """Повертає API ключ залежно від провайдера."""
    if API_PROVIDER == "omdb":
        return OMDB_API_KEY
    elif API_PROVIDER == "tmdb":
        return TMDB_API_KEY
    return None

def is_api_configured() -> bool:
    """Перевіряє, чи налаштовано API."""
    return bool(get_api_key()) and not DEMO_MODE


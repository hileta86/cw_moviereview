import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "movie_reviews.db"
LOG_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"
EXPORT_DIR = BASE_DIR / "exports"


for directory in [DB_PATH.parent, LOG_DIR, ASSETS_DIR, EXPORT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)




API_PROVIDER = os.getenv("API_PROVIDER", "omdb")


OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")
OMDB_BASE_URL = "http://www.omdbapi.com/"


TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
TMDB_BASE_URL = "https://api.themoviedb.org/3/"


REQUEST_TIMEOUT = 10
MAX_RETRIES = 3


DB_CACHE_TTL = 7 * 24 * 60 * 60


DEFAULT_THEME = "Light"
ITEMS_PER_PAGE = 20


MIN_REVIEW_TITLE_LENGTH = 3
MAX_REVIEW_TITLE_LENGTH = 100
MIN_REVIEW_BODY_LENGTH = 10
MAX_REVIEW_BODY_LENGTH = 5000
MIN_RATING = 1
MAX_RATING = 10


LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOG_DIR / "app.log"
LOG_MAX_SIZE = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 5


DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

def get_api_key() -> Optional[str]:
    if API_PROVIDER == "omdb":
        return OMDB_API_KEY
    elif API_PROVIDER == "tmdb":
        return TMDB_API_KEY
    return None

def is_api_configured() -> bool:
    return bool(get_api_key()) and not DEMO_MODE


"""
Модуль для роботи з API фільмів (OMDb або TMDB).
Підтримує кешування та демо-режим.
"""
import time
from typing import List, Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import config
from services.logger import get_logger
from services.db import Database

logger = get_logger()


class MovieAPI:
    """Клас для роботи з API фільмів."""
    
    def __init__(self):
        """Ініціалізує API клієнт."""
        self.db = Database()
        self.session = self._create_session()
        self.demo_data = self._load_demo_data()
    
    def _create_session(self) -> requests.Session:
        """Створює сесію з повторними спробами."""
        session = requests.Session()
        retry_strategy = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session
    
    def _load_demo_data(self) -> List[Dict[str, Any]]:
        """Завантажує демо-дані для офлайн режиму."""
        return [
            {
                "imdbID": "tt0111161",
                "Title": "The Shawshank Redemption",
                "Year": "1994",
                "Poster": "https://m.media-amazon.com/images/M/MV5BNDE3ODcxYzMtY2YzZC00NmNlLWJiNDMtZDViZWM2MzIxZDYwXkEyXkFqcGdeQXVyNjAwNDUxODI@._V1_SX300.jpg",
                "Plot": "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.",
                "Genre": "Drama",
                "Runtime": "142 min",
                "imdbRating": "9.3"
            },
            {
                "imdbID": "tt0068646",
                "Title": "The Godfather",
                "Year": "1972",
                "Poster": "https://m.media-amazon.com/images/M/MV5BM2MyNjYxNmUtYTAwNi00MTYxLWJmNWYtYzZlODY3ZTk3OTFlXkEyXkFqcGdeQXVyNzkwMjQ5NzM@._V1_SX300.jpg",
                "Plot": "The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.",
                "Genre": "Crime, Drama",
                "Runtime": "175 min",
                "imdbRating": "9.2"
            },
            {
                "imdbID": "tt0071562",
                "Title": "The Godfather: Part II",
                "Year": "1974",
                "Poster": "https://m.media-amazon.com/images/M/MV5BMWMwMGQzZTItY2JlNC00OWZiLWIyMDctNDk2ZDQ2YjRjMWQ0XkEyXkFqcGdeQXVyNzkwMjQ5NzM@._V1_SX300.jpg",
                "Plot": "The early life and career of Vito Corleone in 1920s New York City is portrayed, while his son, Michael, expands and tightens his grip on the family crime syndicate.",
                "Genre": "Crime, Drama",
                "Runtime": "202 min",
                "imdbRating": "9.0"
            },
            {
                "imdbID": "tt0468569",
                "Title": "The Dark Knight",
                "Year": "2008",
                "Poster": "https://m.media-amazon.com/images/M/MV5BMTMxNTMwODM0NF5BMl5BanBnXkFtZTcwODAyMTk2Mw@@._V1_SX300.jpg",
                "Plot": "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.",
                "Genre": "Action, Crime, Drama",
                "Runtime": "152 min",
                "imdbRating": "9.0"
            },
            {
                "imdbID": "tt0050083",
                "Title": "12 Angry Men",
                "Year": "1957",
                "Poster": "https://m.media-amazon.com/images/M/MV5BMWU4N2FjNzYtNTVkNC00NzQ0LTg0MjAtYTJlMjFhZGUzNjFkXkEyXkFqcGdeQXVyNjc1NTYyMjg@._V1_SX300.jpg",
                "Plot": "A jury holdout attempts to prevent a miscarriage of justice by forcing his colleagues to reconsider the evidence.",
                "Genre": "Drama",
                "Runtime": "96 min",
                "imdbRating": "9.0"
            },
            {
                "imdbID": "tt0145487",
                "Title": "Spider-Man",
                "Year": "2002",
                "Poster": "https://m.media-amazon.com/images/M/MV5BZDEyN2NhMjgtMjdhNi00MmNlLWE5YTgtZGE4MzNjMTRlMGEwXkEyXkFqcGdeQXVyNDYyMDk5MTU@._V1_SX300.jpg",
                "Plot": "When bitten by a genetically modified spider, a shy teenager gains spider-like abilities that he must use to fight evil as a superhero.",
                "Genre": "Action, Adventure, Sci-Fi",
                "Runtime": "121 min",
                "imdbRating": "7.4"
            },
            {
                "imdbID": "tt0316654",
                "Title": "Spider-Man 2",
                "Year": "2004",
                "Poster": "https://m.media-amazon.com/images/M/MV5BMzY2ODk4NmUtOTVmNi00ZTdkLTlmOWYtMmE2OWVhNTU2OTVkXkEyXkFqcGdeQXVyMTQxNzMzNDI@._V1_SX300.jpg",
                "Plot": "Peter Parker is beset with troubles in his failing personal life as he battles a brilliant scientist named Doctor Otto Octavius.",
                "Genre": "Action, Adventure, Sci-Fi",
                "Runtime": "127 min",
                "imdbRating": "7.4"
            },
            {
                "imdbID": "tt0413300",
                "Title": "Spider-Man 3",
                "Year": "2007",
                "Poster": "https://m.media-amazon.com/images/M/MV5BYTk3MDljOWQtNGI2My00NzE5LTkxMjEtZjI5ZTljMGZjMWY4XkEyXkFqcGdeQXVyODUwOTkwNTk@._V1_SX300.jpg",
                "Plot": "A strange black entity from another world bonds with Peter Parker and causes inner turmoil as he contends with new villains, temptations, and revenge.",
                "Genre": "Action, Adventure, Sci-Fi",
                "Runtime": "139 min",
                "imdbRating": "6.3"
            },
            {
                "imdbID": "tt2250912",
                "Title": "Spider-Man: Homecoming",
                "Year": "2017",
                "Poster": "https://m.media-amazon.com/images/M/MV5BNTk4ODQ1MzgzNl5BMl5BanBnXkFtZTgwMTMyMzM4MTI@._V1_SX300.jpg",
                "Plot": "Peter Parker balances his life as an ordinary high school student in Queens with his superhero alter-ego Spider-Man.",
                "Genre": "Action, Adventure, Comedy",
                "Runtime": "133 min",
                "imdbRating": "7.4"
            },
            {
                "imdbID": "tt4633694",
                "Title": "Spider-Man: Into the Spider-Verse",
                "Year": "2018",
                "Poster": "https://m.media-amazon.com/images/M/MV5BMjMwNDkxMTgzOF5BMl5BanBnXkFtZTgwNTkwNTQ3NjM@._V1_SX300.jpg",
                "Plot": "Teen Miles Morales becomes Spider-Man of his reality, crossing his path with five counterparts from other dimensions to stop a threat for all realities.",
                "Genre": "Animation, Action, Adventure",
                "Runtime": "117 min",
                "imdbRating": "8.4"
            }
        ]
    
    def search_movies(self, query: str) -> List[Dict[str, Any]]:
        """
        Шукає фільми за назвою.
        Спочатку перевіряє локальний кеш, потім API.
        """
        if not query or len(query.strip()) < 2:
            return []
        
        query = query.strip()
        
        # Перевіряємо локальний кеш
        cached_results = self.db.search_movies_local(query)
        if cached_results and len(cached_results) >= 5:
            logger.info(f"Використано кеш для пошуку: {query}")
            return self._format_movies(cached_results)
        
        # Якщо демо-режим або API не налаштовано
        if config.DEMO_MODE or not config.is_api_configured():
            logger.info("Використовується демо-режим")
            return self._filter_demo_data(query)
        
        # Запит до API
        try:
            if config.API_PROVIDER == "omdb":
                results = self._search_omdb(query)
            else:
                results = self._search_tmdb(query)
            
            # Зберігаємо в кеш
            for movie in results:
                self._save_movie_to_cache(movie)
            
            return results
        except Exception as e:
            logger.error(f"Помилка пошуку фільмів: {e}")
            # Повертаємо демо-дані або кеш
            if cached_results:
                return self._format_movies(cached_results)
            return self._filter_demo_data(query)
    
    def _search_omdb(self, query: str) -> List[Dict[str, Any]]:
        """Шукає фільми через OMDb API."""
        url = config.OMDB_BASE_URL
        params = {
            "apikey": config.OMDB_API_KEY,
            "s": query,
            "type": "movie"
        }
        
        response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        if data.get("Response") == "False":
            logger.warning(f"OMDb API помилка: {data.get('Error')}")
            return []
        
        movies = data.get("Search", [])
        results = []
        
        # Отримуємо деталі для кожного фільму
        for movie in movies[:10]:  # Обмежуємо до 10 результатів
            try:
                details = self.get_movie_details(movie.get("imdbID"))
                if details:
                    results.append(details)
            except Exception as e:
                logger.warning(f"Помилка отримання деталей для {movie.get('imdbID')}: {e}")
                # Додаємо базову інформацію
                results.append(self._format_omdb_movie(movie))
        
        return results
    
    def _search_tmdb(self, query: str) -> List[Dict[str, Any]]:
        """Шукає фільми через TMDB API."""
        url = f"{config.TMDB_BASE_URL}search/movie"
        params = {
            "api_key": config.TMDB_API_KEY,
            "query": query,
            "language": "en-US"
        }
        
        response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for movie in data.get("results", [])[:10]:
            results.append(self._format_tmdb_movie(movie))
        
        return results
    
    def get_movie_details(self, api_id: str) -> Optional[Dict[str, Any]]:
        """
        Отримує детальну інформацію про фільм.
        Спочатку перевіряє кеш, потім API.
        """
        # Перевіряємо кеш
        cached = self.db.get_movie(api_id)
        if cached:
            logger.debug(f"Використано кеш для фільму: {api_id}")
            return self._format_cached_movie(cached)
        
        # Якщо демо-режим
        if config.DEMO_MODE or not config.is_api_configured():
            for movie in self.demo_data:
                if movie.get("imdbID") == api_id:
                    return self._format_omdb_movie(movie)
            return None
        
        # Запит до API
        try:
            if config.API_PROVIDER == "omdb":
                movie = self._get_omdb_details(api_id)
            else:
                movie = self._get_tmdb_details(api_id)
            
            if movie:
                self._save_movie_to_cache(movie)
            
            return movie
        except Exception as e:
            logger.error(f"Помилка отримання деталей фільму: {e}")
            return None
    
    def _get_omdb_details(self, imdb_id: str) -> Optional[Dict[str, Any]]:
        """Отримує деталі фільму через OMDb API."""
        url = config.OMDB_BASE_URL
        params = {
            "apikey": config.OMDB_API_KEY,
            "i": imdb_id,
            "plot": "full"
        }
        
        response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        if data.get("Response") == "False":
            return None
        
        return self._format_omdb_movie(data)
    
    def _get_tmdb_details(self, movie_id: str) -> Optional[Dict[str, Any]]:
        """Отримує деталі фільму через TMDB API."""
        url = f"{config.TMDB_BASE_URL}movie/{movie_id}"
        params = {
            "api_key": config.TMDB_API_KEY,
            "language": "en-US"
        }
        
        response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        return self._format_tmdb_movie(data)
    
    def _format_omdb_movie(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Форматує дані фільму з OMDb API."""
        return {
            "api_id": data.get("imdbID", ""),
            "title": data.get("Title", ""),
            "year": data.get("Year", ""),
            "poster_url": data.get("Poster", ""),
            "plot": data.get("Plot", ""),
            "genres": data.get("Genre", ""),
            "runtime": data.get("Runtime", ""),
            "imdb_rating": data.get("imdbRating", ""),
        }
    
    def _format_tmdb_movie(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Форматує дані фільму з TMDB API."""
        poster_path = data.get("poster_path", "")
        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else ""
        
        genres = ", ".join([g.get("name", "") for g in data.get("genres", [])])
        
        return {
            "api_id": str(data.get("id", "")),
            "title": data.get("title", ""),
            "year": data.get("release_date", "")[:4] if data.get("release_date") else "",
            "poster_url": poster_url,
            "plot": data.get("overview", ""),
            "genres": genres,
            "runtime": f"{data.get('runtime', 0)} min" if data.get("runtime") else "",
            "imdb_rating": str(data.get("vote_average", "")),
        }
    
    def _format_cached_movie(self, cached: Dict[str, Any]) -> Dict[str, Any]:
        """Форматує дані фільму з кешу."""
        return {
            "api_id": cached.get("api_id", ""),
            "title": cached.get("title", ""),
            "year": cached.get("year", ""),
            "poster_url": cached.get("poster_url", ""),
            "plot": cached.get("plot", ""),
            "genres": cached.get("genres", ""),
            "runtime": cached.get("runtime", ""),
            "imdb_rating": cached.get("imdb_rating", ""),
        }
    
    def _format_movies(self, movies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Форматує список фільмів."""
        return [self._format_cached_movie(m) for m in movies]
    
    def _filter_demo_data(self, query: str) -> List[Dict[str, Any]]:
        """Фільтрує демо-дані за запитом."""
        query_lower = query.lower()
        filtered = [
            self._format_omdb_movie(movie)
            for movie in self.demo_data
            if query_lower in movie.get("Title", "").lower()
        ]
        return filtered
    
    def _save_movie_to_cache(self, movie: Dict[str, Any]) -> None:
        """Зберігає фільм у кеш."""
        try:
            self.db.save_movie(movie)
        except Exception as e:
            logger.warning(f"Помилка збереження в кеш: {e}")


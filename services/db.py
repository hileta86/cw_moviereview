import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
import json

import config
from services.logger import get_logger

logger = get_logger()


class Database:

    def __init__(self, db_path: Path = config.DB_PATH):
        self.db_path = db_path
        self._init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self) -> None:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    api_id TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    year TEXT,
                    poster_url TEXT,
                    plot TEXT,
                    genres TEXT,
                    runtime TEXT,
                    imdb_rating TEXT,
                    cached_at INTEGER NOT NULL,
                    UNIQUE(api_id)
                )
            """)


            cursor.execute("""
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    api_id TEXT NOT NULL,
                    added_at INTEGER NOT NULL,
                    UNIQUE(api_id)
                )
            """)


            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    api_id TEXT NOT NULL,
                    rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 10),
                    title TEXT NOT NULL,
                    body TEXT NOT NULL,
                    created_at INTEGER NOT NULL,
                    updated_at INTEGER NOT NULL
                )
            """)


            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL DEFAULT 'User',
                    avatar_path TEXT
                )
            """)


            cursor.execute("CREATE INDEX IF NOT EXISTS idx_movies_api_id ON movies(api_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_favorites_api_id ON favorites(api_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_api_id ON reviews(api_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_created_at ON reviews(created_at)")


            cursor.execute("SELECT COUNT(*) FROM profile")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO profile (username) VALUES (?)", ("User",))

            conn.commit()
            logger.info("База даних ініціалізована успішно")
        except sqlite3.Error as e:
            logger.error(f"Помилка ініціалізації БД: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()



    def save_movie(self, movie_data: Dict[str, Any]) -> None:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT OR REPLACE INTO movies
                (api_id, title, year, poster_url, plot, genres, runtime, imdb_rating, cached_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                movie_data.get("api_id"),
                movie_data.get("title", ""),
                movie_data.get("year", ""),
                movie_data.get("poster_url", ""),
                movie_data.get("plot", ""),
                movie_data.get("genres", ""),
                movie_data.get("runtime", ""),
                movie_data.get("imdb_rating", ""),
                int(datetime.now().timestamp())
            ))
            conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Помилка збереження фільму: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_movie(self, api_id: str) -> Optional[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM movies WHERE api_id = ?", (api_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
        finally:
            conn.close()

    def search_movies_local(self, query: str) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM movies
                WHERE title LIKE ?
                ORDER BY cached_at DESC
                LIMIT 50
            """, (f"%{query}%",))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def clear_old_cache(self, ttl: int = config.DB_CACHE_TTL) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cutoff_time = int(datetime.now().timestamp()) - ttl
            cursor.execute("DELETE FROM movies WHERE cached_at < ?", (cutoff_time,))
            deleted = cursor.rowcount
            conn.commit()
            logger.info(f"Видалено {deleted} застарілих записів з кешу")
            return deleted
        finally:
            conn.close()



    def add_favorite(self, api_id: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT OR IGNORE INTO favorites (api_id, added_at)
                VALUES (?, ?)
            """, (api_id, int(datetime.now().timestamp())))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Помилка додавання до обраного: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def remove_favorite(self, api_id: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM favorites WHERE api_id = ?", (api_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def is_favorite(self, api_id: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM favorites WHERE api_id = ?", (api_id,))
            return cursor.fetchone()[0] > 0
        finally:
            conn.close()

    def get_favorites(self) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT m.*, f.added_at as favorite_added_at
                FROM favorites f
                JOIN movies m ON f.api_id = m.api_id
                ORDER BY f.added_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()



    def save_review(self, api_id: str, rating: int, title: str, body: str) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            now = int(datetime.now().timestamp())

            cursor.execute("SELECT id FROM reviews WHERE api_id = ?", (api_id,))
            existing = cursor.fetchone()

            if existing:
                review_id = existing[0]
                cursor.execute("""
                    UPDATE reviews
                    SET rating = ?, title = ?, body = ?, updated_at = ?
                    WHERE id = ?
                """, (rating, title, body, now, review_id))
            else:
                cursor.execute("""
                    INSERT INTO reviews (api_id, rating, title, body, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (api_id, rating, title, body, now, now))
                review_id = cursor.lastrowid

            conn.commit()
            return review_id
        except sqlite3.Error as e:
            logger.error(f"Помилка збереження рецензії: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_review(self, api_id: str) -> Optional[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM reviews WHERE api_id = ?", (api_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
        finally:
            conn.close()

    def get_all_reviews(self, sort_by: str = "created_at", order: str = "DESC") -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            valid_sort = sort_by if sort_by in ["created_at", "updated_at", "rating"] else "created_at"
            valid_order = order if order in ["ASC", "DESC"] else "DESC"

            cursor.execute(f"""
                SELECT r.*, m.title as movie_title, m.year as movie_year, m.poster_url as movie_poster
                FROM reviews r
                LEFT JOIN movies m ON r.api_id = m.api_id
                ORDER BY r.{valid_sort} {valid_order}
            """)
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def search_reviews(self, query: str) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT r.*, m.title as movie_title, m.year as movie_year, m.poster_url as movie_poster
                FROM reviews r
                LEFT JOIN movies m ON r.api_id = m.api_id
                WHERE r.title LIKE ? OR r.body LIKE ? OR m.title LIKE ?
                ORDER BY r.created_at DESC
            """, (f"%{query}%", f"%{query}%", f"%{query}%"))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def delete_review(self, api_id: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM reviews WHERE api_id = ?", (api_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()



    def get_profile(self) -> Dict[str, Any]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM profile LIMIT 1")
            row = cursor.fetchone()
            if row:
                return dict(row)

            cursor.execute("INSERT INTO profile (username) VALUES (?)", ("User",))
            conn.commit()
            return {"id": cursor.lastrowid, "username": "User", "avatar_path": None}
        finally:
            conn.close()

    def update_profile(self, username: str, avatar_path: Optional[str] = None) -> None:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE profile
                SET username = ?, avatar_path = ?
                WHERE id = (SELECT id FROM profile LIMIT 1)
            """, (username, avatar_path))
            conn.commit()
        finally:
            conn.close()



    def export_reviews_to_json(self) -> str:
        reviews = self.get_all_reviews()
        export_data = {
            "export_date": datetime.now().isoformat(),
            "total_reviews": len(reviews),
            "reviews": reviews
        }
        return json.dumps(export_data, indent=2, ensure_ascii=False)


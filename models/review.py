"""
Модель рецензії.
"""
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Review:
    """Модель рецензії користувача."""
    api_id: str
    rating: int
    title: str
    body: str
    created_at: Optional[int] = None
    updated_at: Optional[int] = None
    id: Optional[int] = None
    movie_title: Optional[str] = None
    movie_year: Optional[str] = None
    movie_poster: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Review':
        """Створює об'єкт Review зі словника."""
        return cls(
            id=data.get("id"),
            api_id=data.get("api_id", ""),
            rating=data.get("rating", 1),
            title=data.get("title", ""),
            body=data.get("body", ""),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            movie_title=data.get("movie_title"),
            movie_year=data.get("movie_year"),
            movie_poster=data.get("movie_poster")
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертує об'єкт у словник."""
        return {
            "id": self.id,
            "api_id": self.api_id,
            "rating": self.rating,
            "title": self.title,
            "body": self.body,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "movie_title": self.movie_title,
            "movie_year": self.movie_year,
            "movie_poster": self.movie_poster
        }
    
    def get_formatted_date(self) -> str:
        """Повертає відформатовану дату створення."""
        if not self.created_at:
            return ""
        try:
            dt = datetime.fromtimestamp(self.created_at)
            return dt.strftime("%d.%m.%Y %H:%M")
        except:
            return ""


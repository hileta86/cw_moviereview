"""
Модель фільму.
"""
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class Movie:
    """Модель фільму."""
    api_id: str
    title: str
    year: Optional[str] = None
    poster_url: Optional[str] = None
    plot: Optional[str] = None
    genres: Optional[str] = None
    runtime: Optional[str] = None
    imdb_rating: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Movie':
        """Створює об'єкт Movie зі словника."""
        return cls(
            api_id=data.get("api_id", ""),
            title=data.get("title", ""),
            year=data.get("year"),
            poster_url=data.get("poster_url"),
            plot=data.get("plot"),
            genres=data.get("genres"),
            runtime=data.get("runtime"),
            imdb_rating=data.get("imdb_rating")
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертує об'єкт у словник."""
        return {
            "api_id": self.api_id,
            "title": self.title,
            "year": self.year,
            "poster_url": self.poster_url,
            "plot": self.plot,
            "genres": self.genres,
            "runtime": self.runtime,
            "imdb_rating": self.imdb_rating
        }


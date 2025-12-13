"""
Модель профілю користувача.
"""
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class Profile:
    """Модель профілю користувача."""
    username: str
    avatar_path: Optional[str] = None
    id: Optional[int] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Profile':
        """Створює об'єкт Profile зі словника."""
        return cls(
            id=data.get("id"),
            username=data.get("username", "User"),
            avatar_path=data.get("avatar_path")
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертує об'єкт у словник."""
        return {
            "id": self.id,
            "username": self.username,
            "avatar_path": self.avatar_path
        }


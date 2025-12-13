"""
Екран обраних фільмів.
"""
from typing import List, Dict, Any

from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.button import MDIconButton

from services.db import Database
from services.logger import get_logger
from screens.home import MovieCard

logger = get_logger()


class FavoritesScreen(MDScreen):
    """Екран обраних фільмів."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "favorites"
        self.db = Database()
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        main_layout = MDBoxLayout(orientation="vertical", spacing=10, padding=10)
        
        # Кнопка "Назад"
        from kivymd.uix.button import MDFlatButton
        back_btn = MDFlatButton(
            text="Назад",
            on_release=lambda x: self._go_back()
        )
        main_layout.add_widget(back_btn)
        
        # Заголовок
        title = MDLabel(
            text="Обрані фільми",
            theme_text_color="Primary",
            font_style="H4",
            halign="center",
            size_hint_y=None,
            height=50
        )
        
        # Список фільмів
        scroll = MDScrollView()
        self.favorites_layout = MDGridLayout(
            cols=1,
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        scroll.add_widget(self.favorites_layout)
        
        main_layout.add_widget(title)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def on_enter(self):
        """Викликається при вході на екран."""
        self._load_favorites()
    
    def _load_favorites(self):
        """Завантажує обрані фільми."""
        try:
            favorites = self.db.get_favorites()
            self.favorites_layout.clear_widgets()
            
            if not favorites:
                # Створюємо контейнер для повідомлення
                empty_container = MDBoxLayout(
                    orientation="vertical",
                    spacing=20,
                    size_hint_y=None,
                    adaptive_height=True,
                    padding=40
                )
                
                # Текст повідомлення
                message_label = MDLabel(
                    text="У вас поки що немає обраних фільмів",
                    halign="center",
                    theme_text_color="Secondary",
                    font_style="H6",
                    size_hint_y=None,
                    adaptive_height=True
                )
                message_label.bind(texture_size=message_label.setter('size'))
                
                # Підказка
                hint_label = MDLabel(
                    text="Додайте фільми до обраного,\nнатиснувши кнопку 'Додати до обраного'\nна сторінці деталей фільму",
                    halign="center",
                    theme_text_color="Secondary",
                    font_style="Body1",
                    size_hint_y=None,
                    adaptive_height=True
                )
                hint_label.bind(texture_size=hint_label.setter('size'))
                
                empty_container.add_widget(message_label)
                empty_container.add_widget(hint_label)
                
                self.favorites_layout.add_widget(empty_container)
                return
            
            for movie_data in favorites:
                # Створюємо картку з кнопкою видалення
                card_layout = MDBoxLayout(
                    orientation="horizontal",
                    spacing=10,
                    size_hint_y=None,
                    height=120
                )
                
                movie_card = MovieCard(movie_data, self._on_movie_selected)
                movie_card.size_hint_x = 0.9
                
                delete_btn = MDIconButton(
                    icon="delete",
                    theme_icon_color="Error",
                    size_hint_x=0.1,
                    on_release=lambda x, m=movie_data: self._remove_favorite(m)
                )
                
                card_layout.add_widget(movie_card)
                card_layout.add_widget(delete_btn)
                
                self.favorites_layout.add_widget(card_layout)
        except Exception as e:
            logger.error(f"Помилка завантаження обраних: {e}")
            self._show_message(f"Помилка завантаження: {str(e)}")
    
    def _on_movie_selected(self, movie: Dict[str, Any]):
        """Обробник вибору фільму."""
        if self.manager:
            details_screen = self.manager.get_screen("details")
            details_screen.load_movie(movie)
            self.manager.current = "details"
    
    def _remove_favorite(self, movie: Dict[str, Any]):
        """Видаляє фільм з обраного."""
        try:
            api_id = movie.get("api_id")
            success = self.db.remove_favorite(api_id)
            if success:
                self._show_message("Видалено з обраного")
                self._load_favorites()
        except Exception as e:
            logger.error(f"Помилка видалення з обраного: {e}")
            self._show_message(f"Помилка: {str(e)}")
    
    def _go_back(self):
        """Повертається на головний екран."""
        if self.manager:
            self.manager.current = "home"
    
    def _show_message(self, message: str):
        """Показує повідомлення користувачу."""
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(duration=3)
        snackbar.add_widget(MDLabel(text=message, theme_text_color="Primary"))
        snackbar.open()


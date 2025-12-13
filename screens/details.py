"""
Екран деталей фільму.
"""
import threading
from typing import Dict, Any, Optional

from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.snackbar import Snackbar
from kivy.uix.image import AsyncImage

from services.api import MovieAPI
from services.db import Database
from services.logger import get_logger
from utils.helpers import format_rating, truncate_text

logger = get_logger()


class DetailsScreen(MDScreen):
    """Екран деталей фільму."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "details"
        self.api = MovieAPI()
        self.db = Database()
        self.current_movie: Optional[Dict[str, Any]] = None
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        scroll = MDScrollView()
        
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing=15,
            padding=15,
            size_hint_y=None,
            adaptive_height=True
        )
        
        # Кнопка "Назад"
        back_btn = MDFlatButton(
            text="Назад",
            on_release=lambda x: self._go_back()
        )
        main_layout.add_widget(back_btn)
        
        # Назва фільму
        self.title_label = MDLabel(
            theme_text_color="Primary",
            font_style="H4",
            bold=True,
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        self.title_label.bind(texture_size=self.title_label.setter('size'))
        main_layout.add_widget(self.title_label)
        
        # Постер та основна інформація
        self.poster_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=15,
            size_hint_y=None,
            adaptive_height=True
        )
        
        # Контейнер для постера
        poster_container = MDBoxLayout(
            orientation="vertical",
            size_hint_x=0.35,
            size_hint_y=None,
            height=200
        )
        
        self.poster_image = AsyncImage(
            allow_stretch=True,
            keep_ratio=True,
            size_hint_y=1
        )
        
        # Placeholder для постера
        self.poster_placeholder = MDLabel(
            text="No Image",
            halign="center",
            valign="middle",
            theme_text_color="Secondary",
            font_style="Body1",
            size_hint_y=1
        )
        self.poster_placeholder.opacity = 0
        
        poster_container.add_widget(self.poster_image)
        poster_container.add_widget(self.poster_placeholder)
        
        self.info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=8,
            size_hint_x=0.65
        )
        
        self.year_label = MDLabel(
            theme_text_color="Secondary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        self.year_label.bind(texture_size=self.year_label.setter('size'))
        
        self.rating_label = MDLabel(
            theme_text_color="Secondary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        self.rating_label.bind(texture_size=self.rating_label.setter('size'))
        
        self.runtime_label = MDLabel(
            theme_text_color="Secondary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        self.runtime_label.bind(texture_size=self.runtime_label.setter('size'))
        
        self.genres_label = MDLabel(
            theme_text_color="Secondary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        self.genres_label.bind(texture_size=self.genres_label.setter('size'))
        
        self.info_layout.add_widget(self.year_label)
        self.info_layout.add_widget(self.rating_label)
        self.info_layout.add_widget(self.runtime_label)
        self.info_layout.add_widget(self.genres_label)
        
        self.poster_layout.add_widget(poster_container)
        self.poster_layout.add_widget(self.info_layout)
        
        # Заголовок опису
        plot_title = MDLabel(
            text="Опис:",
            theme_text_color="Primary",
            font_style="Subtitle1",
            bold=True,
            halign="left",
            size_hint_y=None,
            height=30
        )
        
        # Опис
        self.plot_label = MDLabel(
            theme_text_color="Primary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True,
            text_size=(None, None)
        )
        self.plot_label.bind(texture_size=self.plot_label.setter('size'))
        
        # Кнопки дій
        buttons_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=50
        )
        
        self.favorite_btn = MDRaisedButton(
            text="Додати до обраного",
            icon="heart-outline",
            on_release=self._toggle_favorite
        )
        
        self.review_btn = MDRaisedButton(
            text="Написати рецензію",
            icon="pencil",
            on_release=self._write_review
        )
        
        buttons_layout.add_widget(self.favorite_btn)
        buttons_layout.add_widget(self.review_btn)
        
        # Заголовок секції рецензії
        self.review_section_title = MDLabel(
            text="Ваша рецензія:",
            theme_text_color="Primary",
            font_style="Subtitle1",
            bold=True,
            halign="left",
            size_hint_y=None,
            height=30
        )
        self.review_section_title.opacity = 0
        
        # Рецензія користувача
        self.review_card = MDCard(
            orientation="vertical",
            padding=15,
            spacing=12,
            size_hint_y=None,
            adaptive_height=True
        )
        self.review_card.opacity = 0
        
        # Заголовок рецензії та рейтинг в одному рядку
        review_header = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=40,
            adaptive_height=True
        )
        
        self.review_title_label = MDLabel(
            theme_text_color="Primary",
            font_style="H6",
            bold=True,
            halign="left",
            size_hint_x=0.7,
            size_hint_y=None,
            adaptive_height=True
        )
        self.review_title_label.bind(texture_size=self.review_title_label.setter('size'))
        
        self.review_rating_label = MDLabel(
            theme_text_color="Primary",
            font_style="Body1",
            halign="right",
            size_hint_x=0.3,
            size_hint_y=None,
            adaptive_height=True
        )
        self.review_rating_label.bind(texture_size=self.review_rating_label.setter('size'))
        
        review_header.add_widget(self.review_title_label)
        review_header.add_widget(self.review_rating_label)
        
        self.review_body_label = MDLabel(
            theme_text_color="Primary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True,
            text_size=(None, None)
        )
        self.review_body_label.bind(texture_size=self.review_body_label.setter('size'))
        
        edit_review_btn = MDFlatButton(
            text="Редагувати рецензію",
            icon="pencil",
            on_release=self._write_review
        )
        
        self.review_card.add_widget(review_header)
        self.review_card.add_widget(self.review_body_label)
        self.review_card.add_widget(edit_review_btn)
        
        main_layout.add_widget(self.poster_layout)
        main_layout.add_widget(plot_title)
        main_layout.add_widget(self.plot_label)
        main_layout.add_widget(buttons_layout)
        main_layout.add_widget(self.review_section_title)
        main_layout.add_widget(self.review_card)
        
        scroll.add_widget(main_layout)
        self.add_widget(scroll)
    
    def load_movie(self, movie: Dict[str, Any]):
        """Завантажує фільм для відображення."""
        self.current_movie = movie
        api_id = movie.get("api_id")
        
        if not api_id:
            self._show_message("Помилка: відсутній ID фільму")
            return
        
        # Оновлюємо UI
        self._update_ui(movie)
        
        # Перевіряємо, чи є деталі в кеші, якщо ні - завантажуємо
        if not movie.get("plot"):
            thread = threading.Thread(target=self._load_movie_details, args=(api_id,))
            thread.daemon = True
            thread.start()
        
        # Перевіряємо обране та рецензію
        self._check_favorite_status()
        self._load_user_review()
    
    def _load_movie_details(self, api_id: str):
        """Завантажує деталі фільму (у окремому потоці)."""
        try:
            details = self.api.get_movie_details(api_id)
            if details:
                Clock.schedule_once(lambda dt: self._update_ui(details), 0)
                self.current_movie = details
        except Exception as e:
            logger.error(f"Помилка завантаження деталей: {e}")
    
    def _update_ui(self, movie: Dict[str, Any]):
        """Оновлює UI з даними фільму."""
        # Назва
        self.title_label.text = movie.get("title", "Unknown")
        
        # Постер
        poster_url = movie.get("poster_url", "")
        if poster_url and poster_url != "N/A" and poster_url.strip():
            self.poster_image.source = poster_url
            self.poster_image.opacity = 1
            self.poster_placeholder.opacity = 0
        else:
            self.poster_image.source = ""
            self.poster_image.opacity = 0
            self.poster_placeholder.opacity = 1
        
        # Інформація
        self.year_label.text = f"Рік: {movie.get('year', 'N/A')}"
        self.rating_label.text = f"Рейтинг: {format_rating(movie.get('imdb_rating'))}"
        self.runtime_label.text = f"Тривалість: {movie.get('runtime', 'N/A')}"
        self.genres_label.text = f"Жанри: {movie.get('genres', 'N/A')}"
        
        # Опис
        plot = movie.get("plot", "Опис відсутній")
        if not plot or plot == "N/A":
            plot = "Опис відсутній"
        self.plot_label.text = plot
    
    def _check_favorite_status(self):
        """Перевіряє статус обраного."""
        if not self.current_movie:
            return
        
        api_id = self.current_movie.get("api_id")
        is_favorite = self.db.is_favorite(api_id)
        
        if is_favorite:
            self.favorite_btn.text = "Видалити з обраного"
            self.favorite_btn.icon = "heart"
        else:
            self.favorite_btn.text = "Додати до обраного"
            self.favorite_btn.icon = "heart-outline"
    
    def _toggle_favorite(self, *args):
        """Додає/видаляє фільм з обраного."""
        if not self.current_movie:
            return
        
        api_id = self.current_movie.get("api_id")
        is_favorite = self.db.is_favorite(api_id)
        
        if is_favorite:
            success = self.db.remove_favorite(api_id)
            if success:
                self._show_message("Видалено з обраного")
        else:
            success = self.db.add_favorite(api_id)
            if success:
                self._show_message("Додано до обраного")
        
        self._check_favorite_status()
    
    def _load_user_review(self):
        """Завантажує рецензію користувача."""
        if not self.current_movie:
            return
        
        api_id = self.current_movie.get("api_id")
        review = self.db.get_review(api_id)
        
        if review:
            self.review_title_label.text = review.get("title", "")
            self.review_rating_label.text = f"⭐ {review.get('rating', 0)}/10"
            self.review_body_label.text = review.get("body", "")
            self.review_card.opacity = 1
            self.review_section_title.opacity = 1
        else:
            self.review_card.opacity = 0
            self.review_section_title.opacity = 0
    
    def _write_review(self, *args):
        """Переходить на екран написання рецензії."""
        if not self.current_movie:
            return
        
        if self.manager:
            review_screen = self.manager.get_screen("review")
            review_screen.load_movie(self.current_movie)
            self.manager.current = "review"
    
    def _go_back(self):
        """Повертається на попередній екран."""
        if self.manager:
            self.manager.current = "home"
    
    def _show_message(self, message: str):
        """Показує повідомлення користувачу."""
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(duration=3)
        snackbar.add_widget(MDLabel(text=message, theme_text_color="Primary"))
        snackbar.open()


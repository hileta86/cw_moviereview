"""
Екран написання/редагування рецензії.
"""
from typing import Dict, Any, Optional

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.slider import MDSlider
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.card import MDCard

from services.db import Database
from services.logger import get_logger
from utils.helpers import validate_review

logger = get_logger()


class ReviewScreen(MDScreen):
    """Екран написання/редагування рецензії."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "review"
        self.db = Database()
        self.current_movie: Optional[Dict[str, Any]] = None
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing=20,
            padding=20
        )
        
        # Інформація про фільм
        self.movie_info = MDLabel(
            theme_text_color="Primary",
            font_style="H5",
            halign="center",
            size_hint_y=None,
            height=50
        )
        
        # Рейтинг
        rating_layout = MDBoxLayout(
            orientation="vertical",
            spacing=10,
            size_hint_y=None,
            height=100
        )
        
        rating_label = MDLabel(
            text="Рейтинг (1-10):",
            theme_text_color="Primary",
            font_style="Subtitle1",
            halign="left"
        )
        
        self.rating_slider = MDSlider(
            min=1,
            max=10,
            value=5,
            step=1
        )
        self.rating_slider.bind(value=self._on_rating_change)
        
        self.rating_value_label = MDLabel(
            text="5",
            theme_text_color="Primary",
            font_style="H6",
            halign="center"
        )
        
        rating_layout.add_widget(rating_label)
        rating_layout.add_widget(self.rating_slider)
        rating_layout.add_widget(self.rating_value_label)
        
        # Заголовок рецензії
        self.title_field = MDTextField(
            hint_text="Заголовок рецензії",
            mode="fill",
            max_text_length=100
        )
        
        # Текст рецензії
        self.body_field = MDTextField(
            hint_text="Текст рецензії",
            mode="fill",
            multiline=True,
            max_text_length=5000
        )
        
        # Кнопки
        buttons_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=50
        )
        
        save_btn = MDRaisedButton(
            text="Зберегти",
            icon="content-save",
            on_release=self._save_review
        )
        
        delete_btn = MDFlatButton(
            text="Видалити",
            icon="delete",
            on_release=self._delete_review
        )
        
        cancel_btn = MDFlatButton(
            text="Назад",
            on_release=self._cancel
        )
        
        buttons_layout.add_widget(save_btn)
        buttons_layout.add_widget(delete_btn)
        buttons_layout.add_widget(cancel_btn)
        
        main_layout.add_widget(self.movie_info)
        main_layout.add_widget(rating_layout)
        main_layout.add_widget(self.title_field)
        main_layout.add_widget(self.body_field)
        main_layout.add_widget(buttons_layout)
        
        self.add_widget(main_layout)
    
    def load_movie(self, movie: Dict[str, Any]):
        """Завантажує фільм та існуючу рецензію (якщо є)."""
        self.current_movie = movie
        self.movie_info.text = f"{movie.get('title', 'Unknown')} ({movie.get('year', 'N/A')})"
        
        # Завантажуємо існуючу рецензію
        api_id = movie.get("api_id")
        if api_id:
            review = self.db.get_review(api_id)
            if review:
                self.rating_slider.value = review.get("rating", 5)
                self.title_field.text = review.get("title", "")
                self.body_field.text = review.get("body", "")
            else:
                # Очищаємо поля
                self.rating_slider.value = 5
                self.title_field.text = ""
                self.body_field.text = ""
    
    def _on_rating_change(self, instance, value):
        """Оновлює відображення рейтингу."""
        self.rating_value_label.text = str(int(value))
    
    def _save_review(self, *args):
        """Зберігає рецензію."""
        if not self.current_movie:
            self._show_message("Помилка: фільм не вибрано")
            return
        
        title = self.title_field.text.strip()
        body = self.body_field.text.strip()
        rating = int(self.rating_slider.value)
        
        # Валідація
        is_valid, error_msg = validate_review(title, body, rating)
        if not is_valid:
            self._show_message(error_msg)
            return
        
        try:
            api_id = self.current_movie.get("api_id")
            self.db.save_review(api_id, rating, title, body)
            self._show_message("Рецензію збережено")
            
            # Повертаємось на екран деталей
            if self.manager:
                details_screen = self.manager.get_screen("details")
                details_screen.load_movie(self.current_movie)
                self.manager.current = "details"
        except Exception as e:
            logger.error(f"Помилка збереження рецензії: {e}")
            self._show_message(f"Помилка збереження: {str(e)}")
    
    def _delete_review(self, *args):
        """Видаляє рецензію."""
        if not self.current_movie:
            return
        
        try:
            api_id = self.current_movie.get("api_id")
            success = self.db.delete_review(api_id)
            if success:
                self._show_message("Рецензію видалено")
                # Очищаємо поля
                self.title_field.text = ""
                self.body_field.text = ""
                self.rating_slider.value = 5
                
                # Повертаємось на екран деталей
                if self.manager:
                    details_screen = self.manager.get_screen("details")
                    details_screen.load_movie(self.current_movie)
                    self.manager.current = "details"
        except Exception as e:
            logger.error(f"Помилка видалення рецензії: {e}")
            self._show_message(f"Помилка видалення: {str(e)}")
    
    def _cancel(self, *args):
        """Скасовує редагування та повертається назад."""
        if self.manager:
            if self.current_movie:
                details_screen = self.manager.get_screen("details")
                details_screen.load_movie(self.current_movie)
                self.manager.current = "details"
            else:
                self.manager.current = "home"
    
    def _show_message(self, message: str):
        """Показує повідомлення користувачу."""
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(duration=3)
        snackbar.add_widget(MDLabel(text=message, theme_text_color="Primary"))
        snackbar.open()


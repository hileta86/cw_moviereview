"""
Екран моїх рецензій.
"""
from typing import List, Dict, Any

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDIconButton, MDFlatButton
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.snackbar import Snackbar
from kivy.uix.image import AsyncImage

from services.db import Database
from services.logger import get_logger
from models.review import Review
from utils.helpers import truncate_text

logger = get_logger()


class ReviewCard(MDCard):
    """Картка рецензії для списку."""
    
    def __init__(self, review: Dict[str, Any], on_press_callback, **kwargs):
        super().__init__(**kwargs)
        self.review = review
        self.on_press_callback = on_press_callback
        self.orientation = "vertical"
        self.padding = 15
        self.spacing = 10
        self.size_hint_y = None
        self.adaptive_height = True
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI картки."""
        # Заголовок та рейтинг
        header_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=40
        )
        
        title_label = MDLabel(
            text=self.review.get("title", ""),
            theme_text_color="Primary",
            font_style="Subtitle1",
            bold=True,
            halign="left",
            size_hint_x=0.7
        )
        
        rating_label = MDLabel(
            text=f"⭐ {self.review.get('rating', 0)}/10",
            theme_text_color="Primary",
            font_style="Body1",
            halign="right",
            size_hint_x=0.3
        )
        
        header_layout.add_widget(title_label)
        header_layout.add_widget(rating_label)
        
        # Інформація про фільм
        movie_info = MDLabel(
            text=f"{self.review.get('movie_title', 'Unknown')} ({self.review.get('movie_year', 'N/A')})",
            theme_text_color="Secondary",
            font_style="Body2",
            halign="left"
        )
        
        # Текст рецензії
        body_text = truncate_text(self.review.get("body", ""), 200)
        body_label = MDLabel(
            text=body_text,
            theme_text_color="Primary",
            font_style="Body1",
            halign="left",
            size_hint_y=None,
            adaptive_height=True
        )
        body_label.bind(texture_size=body_label.setter('size'))
        
        # Дата
        from datetime import datetime
        created_at = self.review.get("created_at")
        if created_at:
            try:
                date_str = datetime.fromtimestamp(created_at).strftime("%d.%m.%Y")
            except:
                date_str = ""
        else:
            date_str = ""
        
        date_label = MDLabel(
            text=date_str,
            theme_text_color="Secondary",
            font_style="Caption",
            halign="left"
        )
        
        self.add_widget(header_layout)
        self.add_widget(movie_info)
        self.add_widget(body_label)
        self.add_widget(date_label)
    
    def on_touch_down(self, touch):
        """Обробник натискання."""
        if self.collide_point(*touch.pos):
            if self.on_press_callback:
                self.on_press_callback(self.review)
            return True
        return super().on_touch_down(touch)


class MyReviewsScreen(MDScreen):
    """Екран моїх рецензій."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "my_reviews"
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
        
        # Заголовок та пошук
        header_layout = MDBoxLayout(
            orientation="vertical",
            spacing=10,
            size_hint_y=None,
            height=100
        )
        
        title = MDLabel(
            text="Мої рецензії",
            theme_text_color="Primary",
            font_style="H4",
            halign="center",
            size_hint_y=None,
            height=40
        )
        
        search_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=50
        )
        
        self.search_field = MDTextField(
            hint_text="Пошук по рецензіях...",
            mode="fill",
            size_hint_x=0.8,
            on_text_validate=self._on_search
        )
        
        search_btn = MDIconButton(
            icon="magnify",
            on_release=lambda x: self._on_search()
        )
        
        # Сортування
        sort_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=40
        )
        
        sort_label = MDLabel(
            text="Сортувати:",
            theme_text_color="Secondary",
            font_style="Body2",
            size_hint_x=0.3
        )
        
        self.sort_by_date_btn = MDFlatButton(
            text="За датою",
            on_release=lambda x: self._sort_reviews("created_at", "DESC")
        )
        
        self.sort_by_rating_btn = MDFlatButton(
            text="За рейтингом",
            on_release=lambda x: self._sort_reviews("rating", "DESC")
        )
        
        sort_layout.add_widget(sort_label)
        sort_layout.add_widget(self.sort_by_date_btn)
        sort_layout.add_widget(self.sort_by_rating_btn)
        
        search_layout.add_widget(self.search_field)
        search_layout.add_widget(search_btn)
        
        header_layout.add_widget(title)
        header_layout.add_widget(search_layout)
        header_layout.add_widget(sort_layout)
        
        # Список рецензій
        scroll = MDScrollView()
        self.reviews_layout = MDBoxLayout(
            orientation="vertical",
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        scroll.add_widget(self.reviews_layout)
        
        main_layout.add_widget(header_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def on_enter(self):
        """Викликається при вході на екран."""
        self._load_reviews()
    
    def _load_reviews(self, sort_by: str = "created_at", order: str = "DESC"):
        """Завантажує рецензії."""
        try:
            reviews = self.db.get_all_reviews(sort_by=sort_by, order=order)
            self._display_reviews(reviews)
        except Exception as e:
            logger.error(f"Помилка завантаження рецензій: {e}")
            self._show_message(f"Помилка завантаження: {str(e)}")
    
    def _display_reviews(self, reviews: List[Dict[str, Any]]):
        """Відображає список рецензій."""
        self.reviews_layout.clear_widgets()
        
        if not reviews:
            no_reviews = MDLabel(
                text="У вас немає рецензій",
                halign="center",
                theme_text_color="Secondary",
                font_style="H6"
            )
            self.reviews_layout.add_widget(no_reviews)
            return
        
        for review in reviews:
            card = ReviewCard(review, self._on_review_selected)
            self.reviews_layout.add_widget(card)
    
    def _on_review_selected(self, review: Dict[str, Any]):
        """Обробник вибору рецензії."""
        # Завантажуємо фільм та переходимо на екран деталей
        api_id = review.get("api_id")
        if api_id and self.manager:
            # Отримуємо дані фільму з БД
            movie = self.db.get_movie(api_id)
            if movie:
                details_screen = self.manager.get_screen("details")
                details_screen.load_movie(movie)
                self.manager.current = "details"
    
    def _on_search(self, *args):
        """Обробник пошуку."""
        query = self.search_field.text.strip()
        if not query:
            self._load_reviews()
            return
        
        try:
            reviews = self.db.search_reviews(query)
            self._display_reviews(reviews)
        except Exception as e:
            logger.error(f"Помилка пошуку: {e}")
            self._show_message(f"Помилка пошуку: {str(e)}")
    
    def _sort_reviews(self, sort_by: str, order: str):
        """Сортує рецензії."""
        self._load_reviews(sort_by=sort_by, order=order)
    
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


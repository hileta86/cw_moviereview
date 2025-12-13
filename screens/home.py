"""
Головний екран з пошуком фільмів.
"""
import threading
from typing import List, Dict, Any

from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDIconButton, MDFlatButton
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.snackbar import Snackbar
from kivy.uix.image import AsyncImage

from services.api import MovieAPI
from services.logger import get_logger
from models.movie import Movie

logger = get_logger()


class MovieCard(MDCard):
    """Картка фільму для списку результатів."""
    
    def __init__(self, movie: Dict[str, Any], on_press_callback, **kwargs):
        super().__init__(**kwargs)
        self.movie = movie
        self.on_press_callback = on_press_callback
        self.orientation = "horizontal"
        self.padding = 10
        self.spacing = 10
        self.size_hint_y = None
        self.height = 120
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI картки."""
        # Постер
        poster_url = self.movie.get("poster_url", "")
        if poster_url and poster_url != "N/A":
            poster = AsyncImage(
                source=poster_url,
                size_hint_x=0.3,
                allow_stretch=True,
                keep_ratio=True
            )
        else:
            poster = MDLabel(
                text="No Image",
                halign="center",
                size_hint_x=0.3,
                theme_text_color="Secondary"
            )
        
        # Інформація
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=5,
            size_hint_x=0.7
        )
        
        title = MDLabel(
            text=self.movie.get("title", "Unknown"),
            theme_text_color="Primary",
            font_style="Subtitle1",
            bold=True,
            halign="left"
        )
        title.bind(texture_size=title.setter('size'))
        
        year = MDLabel(
            text=f"Year: {self.movie.get('year', 'N/A')}",
            theme_text_color="Secondary",
            font_style="Body2",
            halign="left"
        )
        
        rating = MDLabel(
            text=f"Rating: {self.movie.get('imdb_rating', 'N/A')}",
            theme_text_color="Secondary",
            font_style="Body2",
            halign="left"
        )
        
        info_layout.add_widget(title)
        info_layout.add_widget(year)
        info_layout.add_widget(rating)
        
        self.add_widget(poster)
        self.add_widget(info_layout)
    
    def on_touch_down(self, touch):
        """Обробник натискання на картку."""
        if self.collide_point(*touch.pos):
            if self.on_press_callback:
                self.on_press_callback(self.movie)
            return True
        return super().on_touch_down(touch)


class HomeScreen(MDScreen):
    """Головний екран з пошуком фільмів."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "home"
        self.api = MovieAPI()
        self.search_results: List[Dict[str, Any]] = []
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        main_layout = MDBoxLayout(orientation="vertical", spacing=10, padding=10)
        
        # Навігаційна панель
        nav_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=40
        )
        
        nav_btn_favorites = MDFlatButton(
            text="Обрані",
            icon="heart",
            on_release=lambda x: self._navigate_to("favorites")
        )
        
        nav_btn_reviews = MDFlatButton(
            text="Рецензії",
            icon="book-open-variant",
            on_release=lambda x: self._navigate_to("my_reviews")
        )
        
        nav_btn_settings = MDFlatButton(
            text="Налаштування",
            icon="cog",
            on_release=lambda x: self._navigate_to("settings")
        )
        
        nav_layout.add_widget(nav_btn_favorites)
        nav_layout.add_widget(nav_btn_reviews)
        nav_layout.add_widget(nav_btn_settings)
        
        # Пошукова панель
        search_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=50
        )
        
        self.search_field = MDTextField(
            hint_text="Пошук фільмів...",
            mode="fill",
            size_hint_x=0.8,
            on_text_validate=self._on_search
        )
        
        search_btn = MDIconButton(
            icon="magnify",
            on_release=lambda x: self._on_search()
        )
        
        search_layout.add_widget(self.search_field)
        search_layout.add_widget(search_btn)
        
        # Прогрес-бар
        self.progress = MDProgressBar()
        self.progress.opacity = 0
        
        # Список результатів
        scroll = MDScrollView()
        self.results_layout = MDGridLayout(
            cols=1,
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        scroll.add_widget(self.results_layout)
        
        main_layout.add_widget(nav_layout)
        main_layout.add_widget(search_layout)
        main_layout.add_widget(self.progress)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def _on_search(self, *args):
        """Обробник пошуку."""
        query = self.search_field.text.strip()
        if not query:
            self._show_message("Введіть назву фільму для пошуку")
            return
        
        self._show_progress(True)
        self.results_layout.clear_widgets()
        
        # Запускаємо пошук у окремому потоці
        thread = threading.Thread(target=self._search_movies, args=(query,))
        thread.daemon = True
        thread.start()
    
    def _search_movies(self, query: str):
        """Шукає фільми (виконується в окремому потоці)."""
        try:
            results = self.api.search_movies(query)
            Clock.schedule_once(lambda dt: self._display_results(results), 0)
        except Exception as e:
            logger.error(f"Помилка пошуку: {e}")
            Clock.schedule_once(
                lambda dt: self._show_message(f"Помилка пошуку: {str(e)}"),
                0
            )
        finally:
            Clock.schedule_once(lambda dt: self._show_progress(False), 0)
    
    def _display_results(self, results: List[Dict[str, Any]]):
        """Відображає результати пошуку."""
        self.results_layout.clear_widgets()
        self.search_results = results
        
        if not results:
            # Перевіряємо, чи API налаштовано
            from services.api import MovieAPI
            from config import is_api_configured
            
            if not is_api_configured():
                no_results = MDLabel(
                    text="API не налаштовано\n\nДля пошуку фільмів налаштуйте API ключ:\n1. Створіть файл .env\n2. Додайте OMDB_API_KEY=ваш_ключ\n\nДетальніше в README.md",
                    halign="center",
                    theme_text_color="Secondary",
                    font_style="Body1"
                )
                no_results.bind(texture_size=no_results.setter('size'))
            else:
                no_results = MDLabel(
                    text="Фільми не знайдено",
                    halign="center",
                    theme_text_color="Secondary",
                    font_style="H6"
                )
            self.results_layout.add_widget(no_results)
            return
        
        for movie in results:
            card = MovieCard(movie, self._on_movie_selected)
            self.results_layout.add_widget(card)
    
    def _on_movie_selected(self, movie: Dict[str, Any]):
        """Обробник вибору фільму."""
        if self.manager:
            details_screen = self.manager.get_screen("details")
            details_screen.load_movie(movie)
            self.manager.current = "details"
    
    def _show_progress(self, show: bool):
        """Показує/приховує прогрес-бар."""
        self.progress.opacity = 1 if show else 0
        if show:
            self.progress.value = 50
    
    def _navigate_to(self, screen_name: str):
        """Переходить на вказаний екран."""
        if self.manager:
            self.manager.current = screen_name
    
    def _show_message(self, message: str):
        """Показує повідомлення користувачу."""
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(duration=3)
        snackbar.add_widget(MDLabel(text=message, theme_text_color="Primary"))
        snackbar.open()


"""
Головний файл застосунку Movie Reviews.
"""
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout

from screens.splash import SplashScreen
from screens.home import HomeScreen
from screens.details import DetailsScreen
from screens.review import ReviewScreen
from screens.favorites import FavoritesScreen
from screens.my_reviews import MyReviewsScreen
from screens.settings import SettingsScreen
from services.logger import get_logger
import config

logger = get_logger()


class MovieReviewsApp(MDApp):
    """Головний клас застосунку."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Переконуємось, що тема має правильний формат (Light або Dark)
        theme = config.DEFAULT_THEME
        if theme.lower() == "light":
            theme = "Light"
        elif theme.lower() == "dark":
            theme = "Dark"
        self.theme_cls.theme_style = theme
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "Orange"
    
    def build(self):
        """Створює UI застосунку."""
        # Створюємо менеджер екранів
        self.screen_manager = MDScreenManager()
        
        # Додаємо екрани
        self.screen_manager.add_widget(SplashScreen())
        self.screen_manager.add_widget(HomeScreen())
        self.screen_manager.add_widget(DetailsScreen())
        self.screen_manager.add_widget(ReviewScreen())
        self.screen_manager.add_widget(FavoritesScreen())
        self.screen_manager.add_widget(MyReviewsScreen())
        self.screen_manager.add_widget(SettingsScreen())
        
        # Створюємо головний layout
        main_layout = MDBoxLayout(orientation="vertical")
        
        # Додаємо менеджер екранів
        main_layout.add_widget(self.screen_manager)
        
        logger.info("Застосунок ініціалізовано")
        return main_layout
    
    def _navigate_to(self, screen_name: str):
        """Переходить на вказаний екран."""
        if self.screen_manager.has_screen(screen_name):
            self.screen_manager.current = screen_name
    
    def on_start(self):
        """Викликається при старті застосунку."""
        logger.info("Застосунок запущено")
    
    def on_stop(self):
        """Викликається при закритті застосунку."""
        logger.info("Застосунок закрито")


if __name__ == "__main__":
    try:
        app = MovieReviewsApp()
        app.run()
    except Exception as e:
        logger.error(f"Критична помилка: {e}", exc_info=True)
        raise


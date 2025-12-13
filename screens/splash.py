"""
Екран завантаження (Splash Screen).
"""
from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.progressbar import MDProgressBar

from services.db import Database
from services.logger import get_logger

logger = get_logger()


class SplashScreen(MDScreen):
    """Екран завантаження з ініціалізацією БД."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "splash"
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        layout = MDBoxLayout(
            orientation="vertical",
            spacing=20,
            padding=40,
            md_bg_color=self.theme_cls.bg_dark if self.theme_cls.theme_style == "Dark" else self.theme_cls.bg_light
        )
        
        # Заголовок
        title = MDLabel(
            text="Movie Reviews",
            halign="center",
            theme_text_color="Primary",
            font_style="H3",
            bold=True
        )
        
        # Підзаголовок
        subtitle = MDLabel(
            text="Завантаження...",
            halign="center",
            theme_text_color="Secondary",
            font_style="Body1"
        )
        
        # Прогрес-бар
        self.progress = MDProgressBar()
        
        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(self.progress)
        
        self.add_widget(layout)
    
    def on_enter(self):
        """Викликається при вході на екран."""
        self.progress.value = 0
        Clock.schedule_once(self._initialize, 0.1)
    
    def _initialize(self, dt):
        """Ініціалізує БД та переходить на головний екран."""
        try:
            self.progress.value = 50
            # Ініціалізуємо БД
            db = Database()
            logger.info("База даних ініціалізована")
            
            self.progress.value = 100
            
            # Переходимо на головний екран через 0.5 секунди
            Clock.schedule_once(self._go_to_home, 0.5)
        except Exception as e:
            logger.error(f"Помилка ініціалізації: {e}")
            # Все одно переходимо на головний екран
            Clock.schedule_once(self._go_to_home, 0.5)
    
    def _go_to_home(self, dt):
        """Переходить на головний екран."""
        if self.manager:
            self.manager.current = "home"


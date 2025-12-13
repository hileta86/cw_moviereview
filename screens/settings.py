"""
Екран налаштувань.
"""
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.card import MDCard

from services.db import Database
from services.logger import get_logger
from utils.helpers import export_reviews_to_file

logger = get_logger()


class SettingsScreen(MDScreen):
    """Екран налаштувань."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "settings"
        self.db = Database()
        self._setup_ui()
    
    def _setup_ui(self):
        """Налаштовує UI екрану."""
        main_layout = MDBoxLayout(orientation="vertical", spacing=10, padding=10)
        
        # Кнопка "Назад"
        back_btn = MDFlatButton(
            text="Назад",
            on_release=lambda x: self._go_back()
        )
        main_layout.add_widget(back_btn)
        
        scroll = MDScrollView()
        content = MDBoxLayout(
            orientation="vertical",
            spacing=20,
            padding=(10, 10, 10, 20),
            size_hint_y=None,
            adaptive_height=True,
        )

        # Заголовок
        title = MDLabel(
            text="Налаштування",
            theme_text_color="Primary",
            font_style="H4",
            halign="center",
            size_hint_y=None,
            height=50,
        )
        
        # Тема
        theme_card = MDCard(
            orientation="vertical",
            padding=15,
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        
        theme_label = MDLabel(
            text="Темна тема",
            theme_text_color="Primary",
            font_style="Subtitle1"
        )
        
        theme_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=40,
        )
        
        self.theme_switch = MDSwitch()
        self.theme_switch.active = self.theme_cls.theme_style == "Dark"
        self.theme_switch.bind(active=self._on_theme_change)
        
        theme_label.size_hint_x = 1
        theme_layout.add_widget(theme_label)
        theme_layout.add_widget(self.theme_switch)
        
        theme_card.add_widget(theme_layout)
        
        # Кеш
        cache_card = MDCard(
            orientation="vertical",
            padding=15,
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        
        cache_label = MDLabel(
            text="Очистити кеш",
            theme_text_color="Primary",
            font_style="Subtitle1"
        )
        
        cache_btn = MDFlatButton(
            text="Очистити застарілий кеш",
            icon="delete-sweep",
            on_release=self._clear_cache
        )
        
        cache_card.add_widget(cache_label)
        cache_card.add_widget(cache_btn)
        
        # Експорт
        export_card = MDCard(
            orientation="vertical",
            padding=15,
            spacing=10,
            size_hint_y=None,
            adaptive_height=True
        )
        
        export_label = MDLabel(
            text="Експорт рецензій",
            theme_text_color="Primary",
            font_style="Subtitle1"
        )
        
        export_btn = MDRaisedButton(
            text="Експортувати у JSON",
            icon="export",
            on_release=self._export_reviews
        )
        
        export_card.add_widget(export_label)
        export_card.add_widget(export_btn)
        
        content.add_widget(title)
        content.add_widget(theme_card)
        content.add_widget(cache_card)
        content.add_widget(export_card)
        
        scroll.add_widget(content)

        main_layout.add_widget(scroll)
        self.add_widget(main_layout)
    
    def _on_theme_change(self, instance, value):
        """Обробник зміни теми."""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if app:
            if value:
                app.theme_cls.theme_style = "Dark"
            else:
                app.theme_cls.theme_style = "Light"
            self._show_message("Тему змінено")
    
    def _clear_cache(self, *args):
        """Очищає застарілий кеш."""
        try:
            deleted = self.db.clear_old_cache()
            self._show_message(f"Видалено {deleted} застарілих записів")
        except Exception as e:
            logger.error(f"Помилка очищення кешу: {e}")
            self._show_message(f"Помилка: {str(e)}")
    
    def _export_reviews(self, *args):
        """Експортує рецензії у JSON файл."""
        try:
            reviews_json = self.db.export_reviews_to_json()
            filepath = export_reviews_to_file(reviews_json)
            if filepath:
                self._show_message(f"Рецензії експортовано: {filepath}")
            else:
                self._show_message("Помилка експорту")
        except Exception as e:
            logger.error(f"Помилка експорту: {e}")
            self._show_message(f"Помилка експорту: {str(e)}")
    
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

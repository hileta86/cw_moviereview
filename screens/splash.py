from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.progressbar import MDProgressBar

from services.db import Database
from services.logger import get_logger

logger = get_logger()


class SplashScreen(MDScreen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "splash"
        self._setup_ui()

    def _setup_ui(self):
        layout = MDBoxLayout(
            orientation="vertical",
            spacing=20,
            padding=40,
            md_bg_color=self.theme_cls.bg_dark if self.theme_cls.theme_style == "Dark" else self.theme_cls.bg_light
        )


        title = MDLabel(
            text="Movie Reviews",
            halign="center",
            theme_text_color="Primary",
            font_style="H3",
            bold=True
        )


        subtitle = MDLabel(
            text="Завантаження...",
            halign="center",
            theme_text_color="Secondary",
            font_style="Body1"
        )


        self.progress = MDProgressBar()

        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(self.progress)

        self.add_widget(layout)

    def on_enter(self):
        self.progress.value = 0
        Clock.schedule_once(self._initialize, 0.1)

    def _initialize(self, dt):
        try:
            self.progress.value = 50

            db = Database()
            logger.info("База даних ініціалізована")

            self.progress.value = 100


            Clock.schedule_once(self._go_to_home, 0.5)
        except Exception as e:
            logger.error(f"Помилка ініціалізації: {e}")

            Clock.schedule_once(self._go_to_home, 0.5)

    def _go_to_home(self, dt):
        if self.manager:
            self.manager.current = "home"


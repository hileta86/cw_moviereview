"""
Модуль логування для Movie Reviews застосунку.
Підтримує логування у файл та консоль.
"""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

import config


class AppLogger:
    """Клас для налаштування та управління логуванням."""
    
    _instance: Optional['AppLogger'] = None
    _logger: Optional[logging.Logger] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._logger is None:
            self._setup_logger()
    
    def _setup_logger(self) -> None:
        """Налаштовує логер з обробниками для файлу та консолі."""
        self._logger = logging.getLogger("MovieReviews")
        self._logger.setLevel(getattr(logging, config.LOG_LEVEL, logging.INFO))
        
        # Формат логів
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Обробник для консолі
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)
        
        # Обробник для файлу з ротацією
        file_handler = RotatingFileHandler(
            config.LOG_FILE,
            maxBytes=config.LOG_MAX_SIZE,
            backupCount=config.LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        self._logger.addHandler(file_handler)
    
    def get_logger(self) -> logging.Logger:
        """Повертає налаштований логер."""
        return self._logger


def get_logger() -> logging.Logger:
    """Функція для отримання логера."""
    return AppLogger().get_logger()


# Импортируем все необходимые элементы из credentials.py
from .credentials import (
    TELEGRAM_BOT_TOKEN,
    CLAUDE_API_KEY,
    DEEPSEEK_API_KEY,
    GEMINI_API_KEY,
    SECRET_KEY,
    DATABASE_PASSWORD
)

# Импортируем все необходимые элементы из settings.py
from .settings import (
    APP_NAME,
    DEBUG_MODE,
    VERSION,
    DB_CONFIG,
    LOGGING,
    TELEGRAM,
    MODELS,
    FILE_STORAGE
)

# Создаем список всех экспортируемых переменных
__all__ = [
    # Из credentials.py
    'TELEGRAM_BOT_TOKEN',
    'CLAUDE_API_KEY',
    'DEEPSEEK_API_KEY',
    'GEMINI_API_KEY',
    'SECRET_KEY',
    'DATABASE_PASSWORD',
    
    # Из settings.py
    'APP_NAME',
    'DEBUG_MODE',
    'VERSION',
    'DB_CONFIG',
    'LOGGING',
    'TELEGRAM',
    'MODELS',
    'FILE_STORAGE'
]

# Можно также создать класс для удобной группировки
class Config:
    # Credentials
    TELEGRAM_BOT_TOKEN = TELEGRAM_BOT_TOKEN
    CLAUDE_API_KEY = CLAUDE_API_KEY
    DEEPSEEK_API_KEY = DEEPSEEK_API_KEY
    GEMINI_API_KEY = GEMINI_API_KEY
    SECRET_KEY = SECRET_KEY
    DATABASE_PASSWORD = DATABASE_PASSWORD
    
    # Settings
    APP_NAME = APP_NAME
    DEBUG_MODE = DEBUG_MODE
    VERSION = VERSION
    DB_CONFIG = DB_CONFIG
    LOGGING = LOGGING
    TELEGRAM = TELEGRAM
    MODELS = MODELS
    FILE_STORAGE = FILE_STORAGE

# Экспортируем экземпляр класса Config
config = Config()

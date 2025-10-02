# config/settings.py
import os

def env_bool(name: str, default: bool) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "y", "on")

def env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except Exception:
        return default

class Settings:
    # Базовые
    ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "Джарвис")
    LANGUAGE = os.getenv("LANGUAGE", "ru")
    DEBUG = env_bool("DEBUG", True)
    DEBUG_MODE = DEBUG  # алиас для совместимости
    ASSISTANT_ROLE = os.getenv(
        "ASSISTANT_ROLE",
        "Ты - полезный ассистент, который отвечает на вопросы. И помогает."
    )
    CHATBOT_ROLE = os.getenv(
        "CHATBOT_ROLE",
        "Ты - полезный голосовой ассистент(помощник), который помогает пользователю."
    )

    # Сеть/таймауты
    PORT = env_int("PORT", 5500)
    HOST = os.getenv("HOST", "localhost")
    REQUEST_TIMEOUT = env_int("REQUEST_TIMEOUT", 60)

    # Логи
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "assistant.log")

    # Директории
    DATA_DIR = os.getenv("DATA_DIR", "data")
    TEMP_DIR = os.getenv("TEMP_DIR", "temp")
    CUSTOM_MODELS_DIR = os.getenv("CUSTOM_MODELS_DIR", "./custom_models")

    # Telegram
    TELEGRAM_MAX_WORKERS = env_int("TELEGRAM_MAX_WORKERS", 3)
    TELEGRAM_ADMIN_ID = env_int("TELEGRAM_ADMIN_ID", 0)
    TARGET_CHAT = os.getenv("TARGET_CHAT", None)
    ENABLE_TELEGRAM_POSTING = env_bool("ENABLE_TELEGRAM_POSTING", True)
    ENABLE_AUDIO_SENDING = env_bool("ENABLE_AUDIO_SENDING", True)
    ENABLE_IMAGE_SENDING = env_bool("ENABLE_IMAGE_SENDING", True)
    ENABLE_DOCUMENT_SENDING = env_bool("ENABLE_DOCUMENT_SENDING", True)

    # Браузер/Yandex
    USE_YANDEX_BROWSER_AUTOMATION = env_bool("USE_YANDEX_BROWSER_AUTOMATION", False)
    YANDEX_BROWSER_PATH = os.getenv("YANDEX_BROWSER_PATH", None)
    BROWSER_HEADLESS = env_bool("BROWSER_HEADLESS", True)
    SCREEN_CONFIDENCE = float(os.getenv("SCREEN_CONFIDENCE", "0.9"))

    # Экран/визуал
    ENABLE_SCREEN_ANALYSIS = env_bool("ENABLE_SCREEN_ANALYSIS", True)
    SCREEN_ANALYSIS_PROMPT = os.getenv(
        "SCREEN_ANALYSIS_PROMPT",
        "Опиши, что изображено на экране. Перечисли основные элементы и текст."
    )

    # Мультимедиа/аудио
    TTS_LANGUAGE = os.getenv("TTS_LANGUAGE", "ru")
    TTS_SPEED = env_bool("TTS_SPEED", True)
    TTS_TEMP_DIR = os.getenv("TTS_TEMP_DIR", "temp/")
    TTS_AUDIO_FORMAT = os.getenv("TTS_AUDIO_FORMAT", "mp3")
    SPEECH_RATE = env_int("SPEECH_RATE", 150)
    AUDIO_SETTINGS = {
        'format': os.getenv('AUDIO_FORMAT', 'mp3'),
        'bitrate': os.getenv('AUDIO_BITRATE', '128k'),
        'samplerate': env_int('AUDIO_SAMPLERATE', 44100),
    }

    # Фичи
    ENABLE_MUSIC_GENERATION = env_bool("ENABLE_MUSIC_GENERATION", True)
    ENABLE_IMAGE_GENERATION = env_bool("ENABLE_IMAGE_GENERATION", True)
    CONTEXT_SUPPORT = env_bool("CONTEXT_SUPPORT", True)
    MAX_CONTEXT_HISTORY = env_int("MAX_CONTEXT_HISTORY", 10)

    # AI
    PRIMARY_AI_MODEL = os.getenv("PRIMARY_AI_MODEL", "openai_gpt4o")
    DEFAULT_TTS_SERVICE = os.getenv("DEFAULT_TTS_SERVICE", "pyttsx3_local")
    DEFAULT_ERROR_MESSAGE = os.getenv(
        "DEFAULT_ERROR_MESSAGE",
        "Извините, произошла ошибка при обработке запроса."
    )
    OPENAI_MODEL_GPT4O = os.getenv("OPENAI_MODEL_GPT4O", "gpt-4o")

    # Прочее/ссылки
    BROWSER_URL = os.getenv("BROWSER_URL", "https://ya.ru")
    TELEGRAM_URL = os.getenv("TELEGRAM_URL", "https://web.telegram.org")

    # По желанию: провайдер картинок (оставил структуру, ключи вытаскивай из env)
    IMAGE_PROVIDER = {
        'Google': {
            'enabled': env_bool('IMG_GOOGLE_ENABLED', True),
            'api_key': os.getenv('IMG_GOOGLE_API_KEY', ''),
            'cx_id': os.getenv('IMG_GOOGLE_CX_ID', ''),
            'base_url': os.getenv('IMG_GOOGLE_BASE_URL', 'https://cse.google.com/cse'),
            'max_results': env_int('IMG_GOOGLE_MAX_RESULTS', 10)
        },
    }

settings = Settings()

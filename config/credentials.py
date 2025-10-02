from dotenv import load_dotenv
import os

load_dotenv()

# 1. Telegram Bot Settings
class TelegramBotSettings:
    BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    ADMIN_ID = os.getenv("TELEGRAM_ADMIN_ID")
    API_ID = os.getenv("TG_API_ID")
    API_HASH = os.getenv("TG_API_HASH")

# 2. API Keys
class ApiKeys:
    IMAGE_API = os.getenv("IMAGE_API_KEY")
    OPENAI = os.getenv("OPENAI_API_KEY")
    DEEPSEEK = os.getenv("DEEPSEEK_API_KEY")
    GEMINI = os.getenv("GEMINI_API_KEY")
    CLAUDE = os.getenv("CLAUDE_API_KEY")
    SECRET = os.getenv("SECRET_KEY")
    GOOGLE_SEARCH_API_KEY = os.getenv("")
# 3. Search Engines
class SearchEngines:
    GOOGLE = {
        "API_KEY": os.getenv("GOOGLE_SEARCH_API_KEY"),
        "CX_ID": os.getenv("GOOGLE_CX_ID")
    }
    
    YANDEX = {
        "API_KEY": os.getenv("YANDEX_SEARCH_API_KEY")
    }
    
    IMAGE_SEARCH = {
        "GOOGLE": {
            "API_KEY": os.getenv("IMAGE_SEARCH_GOOGLE_API_KEY"),
            "CX_ID": os.getenv("IMAGE_SEARCH_GOOGLE_CX_ID")
        }
    }

# 4. Credentials
class Credentials:
    USER = {
        "login": os.getenv("APP_USER"),
        "password": os.getenv("APP_PASS")
    }

# 5. Models and Services
class Models:
    OPENAI_MODEL = "gpt-4o"  # Default model
    GOOGLE_CLOUD_SPEECH_ENABLED = True
    YANDEX_SPEECHKIT = {
        "API_KEY": os.getenv("YANDEX_SPEECHKIT_API_KEY"),
        "FOLDER_ID": os.getenv("YANDEX_SPEECHKIT_FOLDER_ID")
    }
    
    AI_SERVICES = {
        "Suno_AI": os.getenv("Suno_AI_API_KEY"),
        "Midjourney": os.getenv("MIDJOURNEY_API_KEY"),
        "Stable_Diffusion": os.getenv("STABLE_DIFFUSION_API_KEY")
    }

# Экспорт необходимых переменных
TELEGRAM_BOT = TelegramBotSettings()
API_KEYS = ApiKeys()
SEARCH = SearchEngines()
CREDS = Credentials()
MODELS = Models()

# Проверка наличия всех ключей
def check_keys():
    missing_keys = []
    
    if not TELEGRAM_BOT.BOT_TOKEN:
        missing_keys.append("TELEGRAM_BOT_TOKEN")
    if not API_KEYS.OPENAI:
        missing_keys.append("OPENAI_API_KEY")
    # Добавляем проверку остальных ключей по необходимости
        
    if missing_keys:
        raise Exception(f"Missing required environment variables: {', '.join(missing_keys)}")
    





#some 
GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY")
YANDEX_SEARCH_API_KEY = os.getenv("YANDEX_SEARCH_API_KEY")
IMAGE_API_KEY = os.getenv("IMAGE_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") 
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") 
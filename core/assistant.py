# core/assistant.py

import os
import logging
import base64
from io import BytesIO
from typing import Any, Dict, List, Optional

# Импорт настроек (экземпляр settings)
from config.settings import settings

# Опциональные зависимости
try:
    import pyautogui
except ImportError:
    pyautogui = None
    logging.warning("pyautogui не установлен. Захват экрана недоступен.")

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None
    logging.warning("pyttsx3 не установлен. TTS недоступен.")

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    webdriver = None
    logging.warning("Selenium/webdriver-manager не установлены. Автоматизация браузера недоступна.")


# ========= Простой TTS менеджер =========
class SimpleTTSManager:
    def __init__(self):
        self.enabled = False
        self.engine = None
        if pyttsx3:
            try:
                self.engine = pyttsx3.init()
                rate = getattr(settings, "SPEECH_RATE", 150)
                self.engine.setProperty("rate", rate)
                self.engine.setProperty("volume", 0.9)
                self.enabled = True
                logging.info("TTS инициализирован через pyttsx3")
            except Exception as e:
                logging.error(f"Ошибка инициализации TTS: {e}")

    def speak(self, text: str):
        if not text:
            return
        if self.enabled and self.engine:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                logging.error(f"Ошибка TTS: {e}")
                print(f"🔊 {text}")
        else:
            print(f"🔊 {text}")


# ========= Основной класс ассистента =========
class Assistant:
    def __init__(
        self,
        search_service: Optional[Any] = None,
        model_manager: Optional[Any] = None,
        command_handler: Optional[Any] = None,
        tts: Optional[Any] = None,
    ):
        # Внешние сервисы
        self.search_service = search_service
        self.model_manager = model_manager
        self.command_handler = command_handler
        self.tts = tts  # внешний TTS, если есть

        # Настройки/флаги с безопасными дефолтами
        self.context_support = getattr(settings, "CONTEXT_SUPPORT", True)
        self.chatbot_role = getattr(
            settings,
            "ASSISTANT_ROLE",
            "Ты полезный ассистент, который отвечает на вопросы.",
        )

        # История
        self.conversation_history: List[Dict[str, str]] = []
        if self.context_support:
            self.conversation_history.append({"role": "system", "content": self.chatbot_role})

        # Встроенный TTS
        self.tts_manager = None if self.tts else SimpleTTSManager()

        # Браузер (по желанию)
        self.yandex_browser_webdriver = None
        if getattr(settings, "USE_YANDEX_BROWSER_AUTOMATION", False):
            self.yandex_browser_webdriver = self.init_yandex_browser_webdriver()

        # Логгер
        self.logger = logging.getLogger(__name__)
        debug_flag = getattr(settings, "DEBUG", getattr(settings, "DEBUG_MODE", False))
        self.logger.setLevel(logging.DEBUG if debug_flag else logging.INFO)

        logging.info("✅ Assistant инициализирован")

    # ---------- Браузер ----------
    def init_yandex_browser_webdriver(self):
        if not webdriver:
            logging.error("Selenium/webdriver-manager не установлены")
            return None
        try:
            options = webdriver.ChromeOptions()
            yandex_path = getattr(settings, "YANDEX_BROWSER_PATH", None)
            if yandex_path:
                options.binary_location = yandex_path

            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

            if getattr(settings, "BROWSER_HEADLESS", False):
                options.add_argument("--headless=new")

            driver_path = ChromeDriverManager().install()
            service = Service(driver_path)
            driver = webdriver.Chrome(service=service, options=options)
            logging.info("WebDriver инициализирован")
            return driver
        except Exception as e:
            logging.error(f"Ошибка инициализации WebDriver: {e}")
            return None

    # ---------- Озвучка ----------
    def speak(self, text: str):
        if not text:
            return
        logging.info(f"Ассистент: {text}")
        # Внешний TTS
        if self.tts:
            try:
                self.tts.speak(text)
                return
            except Exception as e:
                logging.error(f"Ошибка внешнего TTS: {e}")
                print(f"🤖 {text}")
                return
        # Встроенный
        if self.tts_manager:
            self.tts_manager.speak(text)
        else:
            print(f"🤖 {text}")

    # ---------- История ----------
    def add_to_history(self, role: str, content: str):
        if not self.context_support:
            return
        self.conversation_history.append({"role": role, "content": content})
        max_len = getattr(settings, "MAX_CONTEXT_HISTORY", 20)
        # Оставляем системное + последние (max_len-1)
        if len(self.conversation_history) > max_len:
            self.conversation_history = [self.conversation_history[0]] + self.conversation_history[-(max_len - 1):]

    # ---------- Ответ от ИИ ----------
    def get_response_from_ai(self, prompt: str) -> str:
        # Сначала пробуем внешний model_manager (если он есть)
        if self.model_manager:
            try:
                response = self.model_manager.generate_response(prompt)
                self.add_to_history("user", prompt)
                self.add_to_history("assistant", response)
                return response
            except Exception as e:
                logging.error(f"Ошибка model_manager: {e}")

        # Заглушка: простые ответы
        self.add_to_history("user", prompt)
        p = (prompt or "").lower().strip()

        if "привет" in p:
            resp = "Привет! Я твой голосовой помощник. Чем помочь?"
        elif "как дела" in p:
            resp = "Отлично! Готов работать. Что делаем?"
        elif "python" in p:
            resp = "Python — простой и мощный язык. Отлично подходит для новичков!"
        elif "html" in p:
            resp = "HTML — язык разметки, создаёт структуру веб-страниц."
        elif "css" in p:
            resp = "CSS — стили, которые делают страницы красивыми."
        elif "sql" in p:
            resp = "SQL — язык запросов к базам данных: выбирать, фильтровать, считать."
        elif "помощь" in p or "/help" in p:
            resp = "Я могу общаться, объяснять темы, озвучивать ответы. Скажи, что нужно."
        else:
            resp = f"Интересно! Ты сказал: \"{prompt[:50]}...\" Давай разберёмся."
        self.add_to_history("assistant", resp)
        return resp

    # ---------- Обработка сообщений (синхронно) ----------
    def process_message(self, user_input: str):
        try:
            if not user_input:
                return True

            logging.info(f"Обрабатываю: {user_input}")
            t = user_input.strip().lower()

            # Команды
            if t in ("/exit", "выход"):
                self.speak("До встречи!")
                return False

            if t in ("/help", "помощь"):
                help_text = (
                    "Команды:\n"
                    "• просто говори или пиши — отвечу\n"
                    "• помощь /help — справка\n"
                    "• очистить /clear — очистить историю\n"
                    "• выход /exit — завершить\n"
                )
                self.speak(help_text)
                return True

            if t in ("очистить", "/clear", "clear"):
                if self.context_support and self.conversation_history:
                    self.conversation_history = [self.conversation_history[0]]
                else:
                    self.conversation_history = []
                self.speak("История очищена.")
                return True

            # Внешний обработчик команд (если есть)
            if self.command_handler:
                try:
                    handled = self.command_handler.handle(user_input)
                    if handled:
                        return True
                except Exception as e:
                    logging.error(f"Ошибка в command_handler: {e}")

            # Обычная реплика
            resp = self.get_response_from_ai(user_input)
            self.speak(resp)
            return True

        except Exception as e:
            logging.error(f"Ошибка process_message: {e}")
            self.speak("Произошла ошибка при обработке запроса.")
            return True

    # ---------- Скриншот ----------
    def capture_screen(self) -> Optional[str]:
        if not getattr(settings, "ENABLE_SCREEN_ANALYSIS", False) or not pyautogui:
            logging.warning("Захват экрана недоступен (отключён или нет pyautogui).")
            return None
        try:
            img = pyautogui.screenshot()
            buf = BytesIO()
            img.save(buf, format="PNG")
            img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            logging.info("Скриншот сделан")
            return img_b64
        except Exception as e:
            logging.error(f"Ошибка захвата экрана: {e}")
            return None

    # ---------- Анализ экрана (заглушка) ----------
    def analyze_screen(self, question: Optional[str] = None) -> str:
        if not getattr(settings, "ENABLE_SCREEN_ANALYSIS", False):
            return "Анализ экрана отключён в настройках."
        img_b64 = self.capture_screen()
        if not img_b64:
            return "Не удалось сделать скриншот."
        if not question:
            question = getattr(settings, "SCREEN_ANALYSIS_PROMPT", "Что на экране?")
        return f"Анализ экрана: {question}\n[Нужно подключить Vision API для реального анализа]"

    # ---------- Служебные ----------
    def clear_history(self):
        if self.context_support and self.conversation_history:
            self.conversation_history = [self.conversation_history[0]]
        else:
            self.conversation_history = []
        logging.info("История очищена")

    def stop(self):
        try:
            if self.yandex_browser_webdriver:
                self.yandex_browser_webdriver.quit()
                logging.info("WebDriver закрыт")
        except Exception as e:
            logging.error(f"Ошибка при остановке: {e}")

    def __del__(self):
        self.stop()


# Локальный тест
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    a = Assistant()
    for msg in ["Привет", "Расскажи про Python", "помощь", "очистить", "пока", "/exit"]:
        print(f">>> {msg}")
        cont = a.process_message(msg)
        if cont is False:
            break
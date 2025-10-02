import pyttsx3 # Импортируем pyttsx3
import os
import time
from google.cloud import texttospeech
from config import settings, credentials
import logging # Импортируем модуль логирования

class SimpleTTSManager:
    """
    Простой менеджер для озвучивания текста с использованием pyttsx3.
    """
    def __init__(self):
        self.enabled = True # Флаг, указывающий, включен ли TTS
        self.engine = None # Экземпляр pyttsx3 engine
        self.logger = logging.getLogger(__name__ + ".SimpleTTSManager")
        self.logger.setLevel(logging.INFO)

        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150) # Скорость речи (слова в минуту)
            self.engine.setProperty('volume', 0.9) # Громкость
            self.logger.info("SimpleTTSManager: pyttsx3 инициализирован.")
        except ImportError:
            self.engine = None
            self.enabled = False
            self.logger.warning("SimpleTTSManager: pyttsx3 не установлен. TTS будет отключен.")
            print("SimpleTTSManager: pyttsx3 не установлен. TTS будет отключен.") # Дублируем вывод для пользователя

    def synthesize_and_play(self, text: str):
        """
        Озвучивает текст с использованием pyttsx3.
        """
        if not self.enabled or not self.engine:
            self.logger.warning("SimpleTTSManager: TTS отключен или не инициализирован.")
            return False

        if not text:
            self.logger.warning("SimpleTTSManager: Пустой текст для озвучивания.")
            return False

        try:
            self.logger.debug(f"SimpleTTSManager: Озвучиваю: {text[:50]}...")
            self.engine.say(text)
            self.engine.runAndWait() # Блокирующий вызов
            self.logger.info("SimpleTTSManager: Текст озвучен (pyttsx3).")
            return True
        except Exception as e:
            self.logger.error(f"SimpleTTSManager: Ошибка при озвучивании: {e}")
            print(f"SimpleTTSManager: Ошибка при озвучивании: {e}") # Дублируем вывод для пользователя
            return False


class TTSManager:
    def __init__(self):
        self.tts_service = settings.DEFAULT_TTS_SERVICE
        self.tts_client = None
        self.yandex_client = None # Можно добавить для Yandex SpeechKit
        self.logger = logging.getLogger(__name__) # Инициализация логгера
        self.logger.setLevel(logging.INFO) # Установите уровень логирования по умолчанию

        if self.tts_service == "google_cloud" and credentials.GOOGLE_CLOUD_TEXT_TO_SPEECH_ENABLED:
            try:
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials.GOOGLE_CLOUD_SPEECH_CREDENTIALS
                self.tts_client = texttospeech.TextToSpeechClient()
                self.logger.info("TTSManager: Google Cloud TTS инициализирован.")
                print("TTSManager: Google Cloud TTS инициализирован.") # Дублируем вывод для пользователя
            except Exception as e:
                self.logger.error(f"TTSManager: Ошибка инициализации Google Cloud TTS: {e}. Переключаюсь на pyttsx3.")
                print(f"TTSManager: Ошибка инициализации Google Cloud TTS: {e}. Переключаюсь на pyttsx3.") # Дублируем вывод для пользователя
                self.tts_service = "pyttsx3_local"
        elif self.tts_service == "yandex":
            # Здесь должна быть инициализация клиента Yandex SpeechKit, если вы его используете
            # self.yandex_client = YandexSpeechKitClient(api_key=credentials.YANDEX_SPEECHKIT_API_KEY, folder_id=credentials.YANDEX_SPEECHKIT_FOLDER_ID)
            self.logger.warning("TTSManager: Yandex SpeechKit выбран, но клиент не реализован в этом примере.")
            print("TTSManager: Yandex SpeechKit выбран, но клиент не реализован в этом примере.") # Дублируем вывод для пользователя
            self.tts_service = "pyttsx3_local" # По умолчанию переключаемся на локальный
        elif self.tts_service == "pyttsx3_local":
            try:
                self.tts_client = pyttsx3.init()
                # Опционально: настроить голос, скорость и т.д.
                # voices = self.tts_client.getProperty('voices')
                # self.tts_client.setProperty('voice', voices[0].id) # Выбрать голос
                # self.tts_client.setProperty('rate', 150) # Скорость речи
                self.logger.info("TTSManager: pyttsx3 (локальный) инициализирован.")
                print("TTSManager: pyttsx3 (локальный) инициализирован.") # Дублируем вывод для пользователя
            except Exception as e:
                self.logger.error(f"TTSManager: Ошибка инициализации pyttsx3: {e}.")
                print(f"TTSManager: Ошибка инициализации pyttsx3: {e}.") # Дублируем вывод для пользователя
                self.tts_service = "unsupported"
        else:
            self.logger.warning(f"TTSManager: Неизвестный TTS сервис '{self.tts_service}'.")
            print(f"TTSManager: Неизвестный TTS сервис '{self.tts_service}'.") # Дублируем вывод для пользователя
            self.tts_service = "unsupported"

    def synthesize_and_play(self, text: str, lang: str = "ru-RU"):
        """
        Синтезирует текст в речь и воспроизводит его.
        Возвращает True, если успешно, False в случае ошибки.
        """
        if not text:
            self.logger.warning("TTSManager: Пустой текст для озвучивания.")
            return False

        if self.tts_service == "unsupported":
            self.logger.warning(f"TTSManager: TTS не поддерживается. Текст: {text}")
            print(f"TTSManager: TTS не поддерживается. Текст: {text}") # Дублируем вывод для пользователя
            return False

        try:
            if self.tts_service == "google_cloud" and self.tts_client:
                self.logger.debug(f"TTSManager: Использую Google Cloud TTS: {text[:50]}...")
                synthesis_input = texttospeech.SynthesisInput(text=text)
                voice = texttospeech.VoiceSelectionParams(
                    language_code=lang, ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                )
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3
                )
                response = self.tts_client.synthesize_speech(
                    input=synthesis_input, voice=voice, audio_config=audio_config
                )
                # Для воспроизведения нужен сторонний плеер или библиотека (например, simpleaudio, pygame)
                # В данном примере просто сохраним в файл для простоты демонстрации.
                # Для реального ассистента, возможно, потребуется передача аудиопотока.
                filename = f"output_{int(time.time())}.mp3"
                with open(filename, "wb") as out:
                    out.write(response.audio_content)
                self.logger.info(f"TTSManager: Голосовой ответ сохранен в {filename}.")
                print(f"TTSManager: Голосовой ответ сохранен в {filename}. (Для воспроизведения нужен плеер)") # Дублируем вывод для пользователя
                # Здесь можно добавить вызов внешней команды для воспроизведения файла
                # import subprocess
                # subprocess.run(["xdg-open", filename]) # Пример для Linux
                return True

            elif self.tts_service == "pyttsx3_local" and self.tts_client:
                self.logger.debug(f"TTSManager: Использую pyttsx3 TTS: {text[:50]}...")
                self.tts_client.say(text)
                self.tts_client.runAndWait() # Блокирующий вызов, ждет завершения озвучивания
                self.logger.info("TTSManager: Текст озвучен (pyttsx3)")
                return True
        except Exception as e:
            self.logger.error(f"TTSManager: Ошибка при синтезе речи: {e}")
            print(f"TTSManager: Ошибка при синтезе речи: {e}") # Дублируем вывод для пользователя
            return False
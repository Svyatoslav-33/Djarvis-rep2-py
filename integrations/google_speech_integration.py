import logging
import os
import io
import json
import httpx  # Для более удобных HTTP запросов, если нужно
import asyncio  # Исправлено название модуля

# Импорты для Google Cloud
from google.cloud import speech_v1p1beta1 as speech
from google.cloud import texttospeech
from google.api_core.exceptions import GoogleAPIError

from config import settings, credentials

logging = logging.getLogger(__name__)

class GoogleSpeechIntegration:
    def __init__(self, credentials_path: str):
        self.credentials_path = credentials_path
        self.tts_client = None
        self.stt_client = None

        if not self.credentials_path or not os.path.exists(self.credentials_path):
            logging.error("Google Cloud Speech Credentials файл не найден или путь не указан.")
            return

        # Установка переменной окружения для аутентификации
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = self.credentials_path

        try:
            if settings.GOOGLE_CLOUD_TEXT_TO_SPEECH_ENABLED:
                self.tts_client = texttospeech.TextToSpeechClient()
                logging.info("Google Cloud TTS клиент инициализирован.")
            else:
                logging.info("Google Cloud TTS отключен в настройках.")

            if settings.GOOGLE_CLOUD_SPEECH_TO_TEXT_ENABLED:
                self.stt_client = speech.SpeechClient()
                logging.info("Google Cloud STT клиент инициализирован.")
            else:
                logging.info("Google Cloud STT отключен в настройках.")

        except GoogleAPIError as e:
            logging.error(f"Ошибка инициализации Google Cloud клиентов: {e}")
        except Exception as e:
            logging.error(f"Неизвестная ошибка при инициализации Google Cloud: {e}")

    async def recognize_speech_async(self, audio_data: bytes, sample_rate: int, language_code: str = "ru-RU") -> str:
        """
        Распознает речь из аудиоданных с использованием Google Cloud Speech-to-Text.
        """
        if not self.stt_client:
            logging.error("Google Cloud STT клиент не инициализирован.")
            return ""

        if not audio_data:
            return ""

        try:
            audio_content = audio_data  # Аудио уже в байтах

            # Формат аудио (нужно угадать или указать явно, если возможно)
            audio_config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,  # Пример, возможно, придется менять
                sample_rate_hertz=sample_rate,  # Уточните sample_rate для Telegram аудио
                language_code=language_code,
            )

            # Используем асинхронный метод через to_thread
            loop = asyncio.get_running_loop()
            response = await loop.run_in_executor(
                None,  # Использовать дефолтный ThreadPoolExecutor
                lambda: self.stt_client.recognize(config=audio_config, audio={"content": audio_content})
            )

            if response.results:
                transcript = response.results[0].alternatives[0].transcript
                logging.info(f"Google STT: Распознано '{transcript}'")
                return transcript
            else:
                logging.warning("Google STT: Не удалось распознать речь.")
                return ""

        except GoogleAPIError as e:
            logging.error(f"Google Cloud STT API Error: {e}")
            return ""
        except Exception as e:
            logging.error(f"Неизвестная ошибка в Google STT: {e}")
            return ""

    def synthesize_speech(self, text: str, lang: str = "ru-RU", gender: str = "NEUTRAL") -> bytes | None:
        """
        Синтезирует текст в речь с помощью Google Cloud Text-to-Speech.
        Возвращает аудиоконтент в байтах (MP3).
        """
        if not self.tts_client:
            logging.error("Google Cloud TTS клиент не инициализирован.")
            return None

        if not text:
            return None

        try:
            synthesis_input = texttospeech.SynthesisInput(text=text)

            # Выбор голоса (NEUTRAL, MALE, FEMALE)
            ssml_gender = texttospeech.SsmlVoiceGender.NEUTRAL
            if gender.upper() == "MALE":
                ssml_gender = texttospeech.SsmlVoiceGender.MALE
            elif gender.upper() == "FEMALE":
                ssml_gender = texttospeech.SsmlVoiceGender.FEMALE

            voice = texttospeech.VoiceSelectionParams(
                language_code=lang, 
                ssml_gender=ssml_gender
            )

            # Формат аудио - MP3
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3 
            )

            response = self.tts_client.synthesize_speech(
                input=synthesis_input, 
                voice=voice, 
                audio_config=audio_config
            )

            logging.info("Google TTS: Аудио сгенерировано.")
            return response.audio_content

        except GoogleAPIError as e:
            logging.error(f"Google Cloud TTS API Error: {e}")
            return None
        except Exception as e:
            logging.error(f"Неизвестная ошибка в Google TTS: {e}")
            return None

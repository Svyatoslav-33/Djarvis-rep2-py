import os
import base64
from io import BytesIO
from openai import OpenAI, APIError
from config import credentials, settings
import logging 
class OpenAIWrapper:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = None
        if not self.api_key:
            logging.error("OpenAI API ключ не найден в credentials.py")
            return

        try:
            self.client = OpenAI(api_key=self.api_key)
            logging.info("OpenAIWrapper: Клиент инициализирован.")
        except Exception as e:
            logging.error(f"OpenAIWrapper: Ошибка инициализации клиента: {e}")

    def create_chat_completion(self, model: str, messages: list, temperature: float = 0.7, max_tokens: int = 500):
        """
        Создает чат-комплишн для текстовых моделей.
        """
        if not self.client:
            return "API Error: OpenAI клиент недоступен."

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except APIError as e:
            logging.error(f"OpenAI API Error (chat completion): {e}")
            return "API Error: Ошибка API OpenAI."
        except Exception as e:
            logging.error(f"Неизвестная ошибка в OpenAIWrapper (chat completion): {e}")
            return "API Error: Неизвестная ошибка."

    def create_chat_completion_vision(self, model: str, messages: list, temperature: float = 0.7, max_tokens: int = 500):
        """
        Создает чат-комплишн для Vision моделей (с изображением).
        Предполагается, что 'messages' уже в формате Vision API.
        """
        if not self.client:
            return "API Error: OpenAI клиент недоступен."

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except APIError as e:
            logging.error(f"OpenAI API Error (Vision): {e}")
            return "API Error: Ошибка API OpenAI при анализе изображения."
        except Exception as e:
            logging.error(f"Неизвестная ошибка в OpenAIWrapper (Vision): {e}")
            return "API Error: Неизвестная ошибка при анализе изображения."
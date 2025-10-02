import logging
import httpx
import os
import asyncio

from config import settings, credentials

logging = logging.getLogger(__name__)

class SunoAIWrapper:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://suno-api.example.com" # Замените на реальный URL API Suno AI

        if not self.api_key:
            logging.error("Suno AI API Key не найден в credentials.py")
            return

        self.http_client = httpx.AsyncClient()
        logging.info("SunoAIWrapper инициализирован.")

    async def generate_music(self, prompt: str, duration: int = 30) -> str | None:
        """
        Генерирует музыку по текстовому описанию с помощью Suno AI.
        Возвращает URL с музыкой или None в случае ошибки.
        """
        if not self.api_key:
            logging.error("Suno AI API Key отсутствует.")
            return None

        if not prompt:
            logging.warning("Отсутствует описание для генерации музыки.")
            return None

        # TODO: Реализовать реальный вызов API Suno AI
        # Примерный запрос (формат нужно уточнить по документации Suno AI)
        url = f"{self.base_url}/generate" # Пример эндпоинта
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "prompt": prompt,
            "duration": duration, # Длительность трека в секундах (пример)
            # Другие параметры, если есть (например, стиль, жанр)
        }

        try:
            logging.info(f"Запрос к Suno AI API: {prompt[:50]}...")
            response = await self.http_client.post(url, json=payload, headers=headers)
            response.raise_for_status() # Проверка на ошибки HTTP

            data = response.json()

            # Обработка ответа - нужно знать, как Suno AI возвращает URL музыки
            audio_url = data.get("audio_url") # Пример поля
            if audio_url:
                logging.info(f"Suno AI: Музыка успешно сгенерирована. URL: {audio_url}")
                return audio_url
            else:
                logging.warning(f"Suno AI API не вернул URL музыки. Ответ: {data}")
                return None

        except httpx.HTTPStatusError as e:
            logging.error(f"Suno AI API HTTP Error: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logging.error(f"Suno AI API Request Error: {e}")
            return None
        except Exception as e:
            logging.error(f"Неизвестная ошибка в SunoAIWrapper: {e}")
            return None

    def __del__(self):
        if self.http_client:
            asyncio.create_task(self.http_client.aclose()) # Закрываем клиент асинхронно
            logging.info("SunoAIWrapper HTTP клиент закрыт.")

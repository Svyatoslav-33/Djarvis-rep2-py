import logging
import httpx
import os
import asyncio

from config import settings, credentials

logging = logging.getLogger(__name__)

class StableDiffusionWrapper:
    def __init__(self, api_key: str):
        self.api_key = api_key
        # Пример URL API. Может быть Hugging Face Inference API, Replicate, или ваш собственный сервер.
        self.base_url = "https://api.stability.ai/v1/generation" # Пример для Stability AI
        # Или: "https://api.replicate.com/v1/predictions"
        # Или: "http://localhost:5000/sdapi/v1/txt2img" (если у вас локальный сервер)

        if not self.api_key:
            logging.error("Stable Diffusion API Key не найден в credentials.py")
            return

        self.http_client = httpx.AsyncClient()
        logging.info("StableDiffusionWrapper инициализирован.")

    async def generate_image(self, prompt: str, negative_prompt: str = "", width: int = 512, height: int = 512, steps: int = 30) -> str | None:
        """
        Генерирует изображение с помощью Stable Diffusion.
        Возвращает URL изображения или None в случае ошибки.
        """
        if not self.api_key:
            logging.error("Stable Diffusion API Key отсутствует.")
            return None

        if not prompt:
            logging.warning("Отсутствует описание для генерации изображения.")
            return None

        # TODO: Адаптировать под конкретный API Stable Diffusion, который вы используете.
        # Пример для Stability AI API:
        url = self.base_url
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json" # Может потребоваться для некоторых API
        }
        payload = {
            "text_prompts": [{"text": prompt}],
            "width": width,
            "height": height,
            "steps": steps,
            # "samples": 1, # Количество изображений
            # "cfg_scale": 7,
            # "seed": 0,
            # "style_preset": "photographic", # Или другой параметр
        }
        # Если есть negative_prompt, добавьте его (формат зависит от API)
        # if negative_prompt:
        #     payload["text_prompts"].append({"text": negative_prompt, "weight": -1}) # Пример для Stability AI

        try:
            logging.info(f"Запрос к Stable Diffusion API: {prompt[:50]}...")
            response = await self.http_client.post(url, json=payload, headers=headers)
            response.raise_for_status()

            data = response.json()

            # Обработка ответа - нужно знать, как API возвращает URL или данные изображения
            # Для Stability AI:
            image_url = data.get("artifacts", [{}])[0].get("base64") # Получаем base64 изображение
            if image_url:
                # Декодируем base64 и сохраняем как файл, или возвращаем URL, если API предоставляет
                # В данном случае, возвращаем base64 строку, которую нужно будет обработать дальше
                logging.info("Stable Diffusion: Изображение сгенерировано (base64).")
                # Для простоты, вернем base64 строку. Можно также сохранить в файл и вернуть путь.
                return f"data:image/png;base64,{image_url}" 
            else:
                logging.warning(f"Stable Diffusion API не вернул изображение. Ответ: {data}")
                return None

        except httpx.HTTPStatusError as e:
            logging.error(f"Stable Diffusion API HTTP Error: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logging.error(f"Stable Diffusion API Request Error: {e}")
            return None
        except Exception as e:
            logging.error(f"Неизвестная ошибка в StableDiffusionWrapper: {e}")
            return None

    def __del__(self):
        if self.http_client:
            asyncio.create_task(self.http_client.aclose())
            logging.info("StableDiffusionWrapper HTTP клиент закрыт.")
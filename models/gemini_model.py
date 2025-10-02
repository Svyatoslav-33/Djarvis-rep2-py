import requests
from config.credentials import GEMINI_API_KEY
from models.base_model import BaseLLM
from requests.exceptions import RequestException

class GeminiModel(BaseLLM):
    def __init__(self, api_key: str = GEMINI_API_KEY):
        super().__init__()
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
        self.max_tokens = 4096
        self.temperature = 0.6
        self.top_p = 0.9

    def generate_response(self, prompt: str) -> str:
        try:
            params = {"key": self.api_key}
            data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "maxOutputTokens": self.max_tokens,
                    "temperature": self.temperature,
                    "topP": self.top_p
                }
            }

            response = requests.post(
                self.base_url,
                params=params,
                json=data,
                timeout=30
            )
            
            response.raise_for_status()
            return response.json()['candidates'][0]['content']['parts'][0]['text']

        except RequestException as e:
            return f"❌ Ошибка Gemini: {str(e)}"
        except (KeyError, IndexError):
            return "❌ Некорректный формат ответа от API"
        except Exception as e:
            return f"❌ Неизвестная ошибка: {str(e)}"

    def set_parameters(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

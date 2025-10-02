import requests
from config.credentials import CLAUDE_API_KEY
from models.base_model import BaseLLM

class ClaudeModel(BaseLLM):
    def __init__(self, api_key: str = CLAUDE_API_KEY):
        super().__init__()
        self.api_key = api_key
        self.base_url = "https://api.anthropic.com/v1/messages"
        self.model_name = "claude-3-opus-20240229"
        self.max_tokens = 2048
        self.temperature = 0.5

    def generate_response(self, prompt: str) -> str:
        try:
            headers = {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            data = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }
            
            response = requests.post(
                self.base_url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            response.raise_for_status()
            return response.json()["content"][0]["text"]
            
        except requests.exceptions.RequestException as e:
            return f"❌ Ошибка Claude: {str(e)}"
        except KeyError:
            return "❌ Некорректный формат ответа от API"

    def set_parameters(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

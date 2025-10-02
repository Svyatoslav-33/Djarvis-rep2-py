# models/deepseek_model.py
from .base_model import BaseLLM

class DeepSeekModel(BaseLLM):
    """Заглушка: отключено. Используем локальную модель."""
    def __init__(self, api_key: str = None):
        super().__init__()

    def generate_response(self, prompt: str) -> str:
        return "Локальный режим: внешняя модель DeepSeek отключена. Используйте локальную FreeLocalModel."

    def set_parameters(self, **kwargs):
        pass

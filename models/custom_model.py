# models/custom_model.py
from .base_model import BaseLLM
from .free_local_model import FreeLocalModel

class CustomLLM(BaseLLM):
    """
    Лёгкая локальная модель без transformers.
    Можно использовать вместо любых внешних API.
    """
    def __init__(self, style: str = "обучающий", max_len: int = 400):
        super().__init__()
        self.inner = FreeLocalModel(style=style, max_len=max_len)

    def generate_response(self, prompt: str) -> str:
        return self.inner.generate_response(prompt)

    def set_parameters(self, **kwargs):
        self.inner.set_parameters(**kwargs)

# models/base_model.py
class BaseLLM:
    def __init__(self):
        pass

    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError("Метод должен быть реализован в наследниках")

    def set_parameters(self, **kwargs):
        raise NotImplementedError("Метод должен быть реализован в наследниках")

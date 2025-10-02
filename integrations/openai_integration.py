# Пример файла, если он у вас есть.
# Его задача - инкапсулировать вызовы к OpenAI API.
# В новом assistant.py мы сделали вызовы напрямую, но можно вернуть этот шаблон.

from openai import OpenAI, APIError
from config import credentials

class OpenAIWrapper:
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                print("OpenAIWrapper: Клиент инициализирован.")
            except APIError as e:
                print(f"OpenAIWrapper: Ошибка инициализации клиента: {e}")
        else:
            print("OpenAIWrapper: API ключ не найден.")

    def create_chat_completion(self, model: str, messages: list, temperature: float = 0.7, max_tokens: int = 500):
        """
        Создает чат-комплишн, поддерживая Vision API.
        """
        if not self.client:
            return "OpenAI клиент недоступен."

        try:
            # Проверяем, есть ли в сообщениях изображение (для Vision)
            is_vision_request = False
            if messages and messages[-1].get("role") == "user" and isinstance(messages[-1].get("content"), list):
                for item in messages[-1]["content"]:
                    if item.get("type") == "image_url":
                        is_vision_request = True
                        break

            if is_vision_request:
                # Для Vision API формат сообщений отличается
                # Здесь предполагается, что `messages` уже в нужном формате для Vision
                pass # `client.chat.completions.create` уже будет вызываться с правильным форматом

            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except APIError as e:
            print(f"OpenAI API Error: {e}")
            return f"Ошибка API OpenAI: {e}"
        except Exception as e:
            print(f"Неизвестная ошибка в OpenAIWrapper: {e}")
            return f"Неизвестная ошибка: {e}"

# Пример использования (в assistant.py)
# from integrations.openai_integration import OpenAIWrapper
# ...
# openai_wrapper = OpenAIWrapper(api_key=credentials.OPENAI_API_KEY)
# response = openai_wrapper.create_chat_completion(
#     model=settings.OPENAI_MODEL_GPT4O,
#     messages=formatted_messages, # Ваши сообщения в нужном формате
# )
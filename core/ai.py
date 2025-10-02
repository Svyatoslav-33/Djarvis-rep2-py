import openai
import logging
from typing import List, Dict, Optional, Any
import os # Добавлено для работы с переменными окружения

class AIHandler:
    """
    Класс для взаимодействия с OpenAI API.
    """
    def __init__(self, api_key: Optional[str] = None, model_engine: str = "text-davinci-003"):
        """
        Инициализация AIHandler.

        Args:
            api_key: Ключ API OpenAI. Если не предоставлен, попытается загрузить из переменной окружения OPENAI_API_KEY.
            model_engine: Имя модели OpenAI для использования.
        """
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO) # Установите желаемый уровень логирования

        if api_key:
            self.api_key = api_key
        else:
            try:
                from config.credentials import OPENAI_API_KEY
                self.api_key = OPENAI_API_KEY
            except ImportError:
                self.logger.error("Не удалось импортировать OPENAI_API_KEY из config.credentials. Убедитесь, что файл credentials.py существует и содержит ваш ключ.")
                self.api_key = os.environ.get("OPENAI_API_KEY") # Попытка получить API Key из переменной окружения
                if not self.api_key:
                    self.logger.error("OPENAI_API_KEY не найден в config.credentials или в переменных окружения.")
                    raise ValueError(
                        "Необходим ключ API OpenAI. Установите OPENAI_API_KEY в config.credentials или в переменных окружения.")

        openai.api_key = self.api_key
        self.model_engine = model_engine
        self.logger.info(f"AIHandler initialized with model: {self.model_engine[:10]}... and API key: {self.api_key[:5]}... ")

    def generate_response(self, prompt: str, context: Optional[List[Dict[str, str]]] = None) -> str:
        """
        Генерирует ответ на основе запроса.

        Args:
            prompt: Запрос пользователя.
            context: Список предыдущих сообщений в формате [{"role": "user"|"assistant", "content": "текст"}]. Необязательно. Может использоваться для поддержания контекста.

        Returns:
            Сгенерированный ответ.

        Raises:
            Exception: Если произошла ошибка при обращении к API OpenAI.
        """
        try:
            if context:
                # Используем чат-формат, если предоставлен контекст
                messages = [{"role": msg["role"], "content": msg["content"]} for msg in context]
                messages.append({"role": "user", "content": prompt}) # Добавляем текущий запрос
                self.logger.debug(f"Отправка запроса в формате чата с контекстом: {prompt[:50]}...")
                response = openai.ChatCompletion.create(
                    model=self.model_engine, # Используем указанную модель
                    messages=messages,
                    max_tokens=150, # Можно настроить
                )
                return response.choices[0].message.content.strip()

            else:
                # Используем Completion, если контекст не предоставлен (для обратной совместимости и простых запросов)
                self.logger.debug(f"Отправка запроса в формате Completion: {prompt[:50]}...")
                response = openai.Completion.create(
                    engine=self.model_engine,
                    prompt=prompt,
                    max_tokens=150 # Можно настроить
                )
                return response.choices[0].text.strip()

        except openai.error.OpenAIError as e:
            self.logger.error(f"Ошибка при обращении к OpenAI: {e}")
            raise # Передаем исключение дальше, чтобы обработать его в вызывающем коде

        except Exception as e:
            self.logger.error(f"Неизвестная ошибка при генерации ответа: {e}")
            raise


# Добавляем класс ModelManager
class ModelManager:
    """
    Класс для управления различными моделями AI (в данном случае, OpenAI).
    """
    def __init__(self, openai_handler: AIHandler):
        """
        Инициализация ModelManager.

        Args:
            openai_handler: Экземпляр AIHandler для взаимодействия с OpenAI API.
        """
        self.openai_handler = openai_handler
        self.logger = logging.getLogger(__name__ + ".ModelManager") # Создаем отдельный логгер для ModelManager
        self.logger.setLevel(logging.INFO) # Установите желаемый уровень логирования


    def generate_response(self, prompt: str, context: Optional[List[Dict[str, str]]] = None) -> str:
        """
        Генерирует ответ, используя выбранную модель (OpenAI).

        Args:
            prompt: Запрос пользователя.
            context: Список предыдущих сообщений (для контекста).

        Returns:
            Сгенерированный ответ.

        Raises:
            Exception: Если произошла ошибка при генерации ответа.
        """
        try:
            response = self.openai_handler.generate_response(prompt, context)
            self.logger.debug(f"Ответ сгенерирован: {response[:50]}...") # Log the first 50 characters of the response.
            return response
        except Exception as e:
            self.logger.error(f"Ошибка при генерации ответа: {e}")
            raise # Передаем исключение дальше
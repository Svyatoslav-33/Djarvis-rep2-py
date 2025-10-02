import logging
from typing import Any, Dict, List, Optional
import re
import json

class AssistantUtils:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def clean_text(self, text: str) -> str:
        """
        Очистка текста от лишних символов
        """
        # Удаление лишних пробелов
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def validate_input(self, data: Any) -> bool:
        """
        Проверка входных данных
        """
        if data is None:
            self.logger.warning("Получены пустые данные")
            return False
        return True

    def parse_json(self, json_str: str) -> Optional[Dict]:
        """
        Парсинг JSON строки
        """
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            self.logger.error(f"Ошибка при парсинге JSON: {str(e)}")
            return None

    def format_response(self, response: str) -> str:
        """
        Форматирование ответа перед отправкой
        """
        return f"Ответ: {response}"

    def extract_mentions(self, text: str) -> List[str]:
        """
        Извлечение упоминаний из текста
        """
        # Пример регулярного выражения для поиска упоминаний
        mentions = re.findall(r'@\w+', text)
        return mentions

    def check_permissions(self, user_id: int) -> bool:
        """
        Проверка прав доступа пользователя
        """
        # Здесь можно добавить логику проверки прав
        return True

    def log_message(self, message: str, level: str = 'info'):
        """
        Логирование сообщений
        """
        if level == 'error':
            self.logger.error(message)
        elif level == 'warning':
            self.logger.warning(message)
        else:
            self.logger.info(message)

# Пример использования
if __name__ == "__main__":
    utils = AssistantUtils()
    print(utils.clean_text("   Привет, мир!   "))
    print(utils.parse_json('{"key": "value"}'))

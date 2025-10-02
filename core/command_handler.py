# core/command_handler.py
# -*- coding: utf-8 -*-

import re
from typing import Optional, Dict, Callable, Tuple


class CommandHandler:
    """
    Универсальный обработчик команд.
    Работает без внешних зависимостей, поддерживает синонимы и префикс '/'.
    
    Использование с ассистентом:
      handled = handler.handle(message)
      if handled:
          resp = handler.last_response  # готовый ответ для озвучки/вывода
    Или:
      handled, resp = handler.handle_and_get(message)
      if handled: speak(resp)
    """

    def __init__(self, search_service=None):
        self.search_service = search_service
        self.preprocessors = [self.default_preprocessing]
        self.last_response: Optional[str] = None

        # Карта команд -> обработчик
        self.commands: Dict[str, Callable[[str], str]] = {
            # приветствия/помощь/выход
            'привет': self.handle_greet,
            'hi': self.handle_greet,
            'hello': self.handle_greet,

            'пока': self.handle_bye,
            'bye': self.handle_bye,

            'помощь': self.handle_help,
            'help': self.handle_help,
            '/help': self.handle_help,
            '?': self.handle_help,

            # поиск/настройки
            'поиск': self.handle_search,
            '/search': self.handle_search,

            'настрой': self.handle_settings,
            'настройки': self.handle_settings,
            '/settings': self.handle_settings,

            # служебные
            '/clear': self.handle_clear,
            'очистить': self.handle_clear,

            '/exit': self.handle_exit,
            'выход': self.handle_exit,
        }

    # --------------------- Публичные методы ---------------------

    def add_preprocessor(self, preprocessor):
        """Добавить предобработчик текста (функция: str -> str)."""
        self.preprocessors.append(preprocessor)

    def handle_and_get(self, message: str) -> Tuple[bool, Optional[str]]:
        """
        Обрабатывает сообщение и сразу возвращает (handled, response).
        Удобно для ассистента, чтобы озвучить ответ.
        """
        handled = self.handle(message)
        return handled, (self.last_response if handled else None)

    def handle(self, message: str) -> bool:
        """
        Главный метод: парсит и выполняет команду.
        Возвращает True, если это команда и она успешно обработана.
        Ответ хранится в self.last_response.
        """
        if not isinstance(message, str):
            self.last_response = None
            return False

        # Предобработка (нормализация)
        for pre in self.preprocessors:
            message = pre(message)

        data = self.parse_command(message)
        if not data:
            self.last_response = None
            return False

        self.last_response = self.execute(data)
        return True

    # --------------------- Внутренние утилиты ---------------------

    @staticmethod
    def default_preprocessing(text: str) -> str:
        """Базовая очистка: trim, lower, сжатие пробелов."""
        if not isinstance(text, str):
            return ""
        t = text.strip().lower()
        t = re.sub(r'\s+', ' ', t)
        return t

    def parse_command(self, message: str) -> Optional[Dict[str, str]]:
        """
        Парсит входящее сообщение и определяет команду + параметры.
        Поддерживает:
          - команды с префиксом '/', например: "/help", "/search python"
          - натуральные команды: "привет", "поиск html таблицы"
        """
        if not message:
            return None

        # Если начинается с '/', считаем первым токеном команду
        if message.startswith('/'):
            parts = message.split(' ', 1)
            cmd = parts[0]
            params = parts[1].strip() if len(parts) > 1 else ""
            handler = self._match_command(cmd)
            return {'command': handler, 'params': params} if handler else None

        # Иначе ищем команду по известным ключевым словам в начале строки
        for key in self.commands.keys():
                        if message.startswith(key):
                            params = message[len(key):].strip()
        return {'command': key, 'params': params}
        return None

    def _match_command(self, raw_cmd: str) -> Optional[str]:
        """Находит команду в self.commands по ключу (учитывая синонимы)."""
        if raw_cmd in self.commands:
            return raw_cmd
        # Доп. соответствия без строгого равенства
        aliases = {
            '/h': '/help',
            '/s': '/search',
            '/set': '/settings',
            '/cls': '/clear',
            '/quit': '/exit',
        }
        mapped = aliases.get(raw_cmd)
        if mapped and mapped in self.commands:
            return mapped
        return None

    def execute(self, command_data: Dict[str, str]) -> str:
        """
        Выполняет команду с параметрами и возвращает ответ (строка).
        """
        if not command_data:
            return "Ошибка: пустая команда."

        cmd = command_data.get('command', '')
        params = command_data.get('params', '')

        handler = self.commands.get(cmd)
        if not handler:
            return "Неизвестная команда. Напишите 'помощь' или /help."

        try:
            return handler(params)
        except Exception as e:
            return f"Ошибка при выполнении команды: {e}"

    # --------------------- Обработчики команд ---------------------

    def handle_greet(self, params: str) -> str:
        addon = f" {params}" if params else ""
        return f"Здравствуйте! Как я могу вам помочь?{addon}"

    def handle_bye(self, params: str) -> str:
        return "До свидания! Всего доброго!"

    def handle_help(self, params: str) -> str:
        return (
            "Доступные команды:\n"
            "- привет | hi | hello\n"
            "- пока | bye\n"
            "- помощь | help | /help\n"
            "- поиск <запрос> | /search <запрос>\n"
            "- настрой(ки) | /settings\n"
            "- очистить | /clear\n"
            "- выход | /exit\n"
        )

    def handle_search(self, params: str) -> str:
        q = params or "(пустой запрос)"
        if self.search_service:
            try:
                results = self.search_service.search(q)
                # Ожидаем, что results — список строк или объектов
                if not results:
                    return f"Ничего не найдено по запросу: {q}"
                if isinstance(results, list):
                    top = results[:3]
                    formatted = "\n".join(str(x) for x in top)
                    return f"Результаты по '{q}':\n{formatted}"
                return f"Результаты по '{q}':\n{results}"
            except Exception as e:
                return f"Ошибка поиска: {e}"
        return f"Ищу информацию по запросу: {q} (локальный режим)"

    def handle_settings(self, params: str) -> str:
        return "Открываю настройки... (пока заглушка)"

    def handle_clear(self, params: str) -> str:
        # Возвращаем текст; очистку истории выполняет ассистент по этому намерению.
        return "История очищена."

    def handle_exit(self, params: str) -> str:
        # Ассистент может интерпретировать это как сигнал завершения диалога.
        return "Выход из ассистента. До встречи!"
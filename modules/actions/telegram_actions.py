from dataclasses import dataclass
from typing import List, Dict

@dataclass
class TelegramPrompt:
    system_message: str
    user_template: str
    response_rules: List[str]
    examples: Dict[str, str]

TELEGRAM_PROMPTS = {
    "send_message": TelegramPrompt(
        system_message="Ты должен отправить сообщение в Telegram. Извлеки получателя и текст сообщения.",
        user_template="Напиши {recipient} сообщение: {message}",
        response_rules=[
            "Проверить существование чата",
            "Подтвердить отправку",
            "Обработать спецсимволы"
        ],
        examples={
            "example1": "Напиши @ivanov 'Привет! Как дела?'",
            "example2": "Отправь сообщение 'Напоминаю о встрече' в чат 'Работа'"
        }
    ),
    
    "schedule_message": TelegramPrompt(
        system_message="Запланируй отправку сообщения в Telegram на определенное время.",
        user_template="Запланируй отправку сообщения {message} в {time}",
        response_rules=[
            "Проверить формат времени",
            "Подтвердить запланированную задачу",
            "Сохранить в планировщике"
        ],
        examples={
            "example1": "Напомни в 18:00 позвонить маме",
            "example2": "Запланируй сообщение 'С Днем Рождения!' на завтра 9:00"
        }
    )
}

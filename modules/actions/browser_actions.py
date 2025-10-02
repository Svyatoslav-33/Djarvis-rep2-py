from dataclasses import dataclass
from typing import Dict, List

@dataclass
class BrowserPrompt:
    base: str
    variables: Dict[str, str]
    examples: List[str]

BROWSER_PROMPTS = {
    "open_browser": BrowserPrompt(
        base="Пользователь просит открыть браузер. Определи тип браузера и выполни действие.",
        variables={
            "browser_types": "chrome|firefox|yandex|safari|edge",
            "action": "открыть|закрыть|обновить"
        },
        examples=[
            "Открой Яндекс.Браузер и перейди на сайт {url}",
            "Запусти Chrome в режиме инкогнито"
        ]
    ),
    
    "navigate": BrowserPrompt(
        base="Обработай запрос на навигацию в браузере",
        variables={
            "action": "перейти|обновить|назад|вперед",
            "url": "URL-адрес"
        },
        examples=[
            "Перейди на сайт {url}",
            "Вернись на предыдущую страницу"
        ]
    )
}

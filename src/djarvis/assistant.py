from collections.abc import Sequence

from djarvis.config import Settings
from djarvis.providers import ChatProvider, Message, create_provider

SYSTEM_PROMPT = (
    "You are Djarvis, a helpful assistant. Reply in the language used by the user. "
    "Be clear, practical, and honest when you are unsure."
)


class Assistant:
    def __init__(self, provider: ChatProvider, settings: Settings) -> None:
        self.provider = provider
        self.settings = settings

    async def reply(
        self,
        message: str,
        history: Sequence[Message] = (),
    ) -> str:
        prompt = message.strip()
        if not prompt:
            raise ValueError("Message cannot be empty.")

        messages: list[Message] = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history[-self.settings.max_history_messages :])
        messages.append({"role": "user", "content": prompt})
        return await self.provider.complete(messages)


def create_assistant(settings: Settings) -> Assistant:
    return Assistant(create_provider(settings), settings)

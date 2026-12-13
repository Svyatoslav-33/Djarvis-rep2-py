from collections.abc import Sequence
from typing import Protocol

import httpx

from djarvis.config import Settings

Message = dict[str, str]


class ProviderError(RuntimeError):
    """Raised when an AI provider cannot return a usable response."""


class ChatProvider(Protocol):
    async def complete(self, messages: Sequence[Message]) -> str: ...


class HttpChatProvider:
    def __init__(
        self,
        *,
        timeout: float,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.timeout = timeout
        self.transport = transport

    async def post(self, url: str, payload: dict, headers: dict[str, str]) -> dict:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                transport=self.transport,
            ) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException as exc:
            raise ProviderError("The AI provider timed out.") from exc
        except httpx.HTTPStatusError as exc:
            raise ProviderError(
                f"The AI provider returned HTTP {exc.response.status_code}."
            ) from exc
        except httpx.RequestError as exc:
            raise ProviderError("Could not connect to the AI provider.") from exc
        except ValueError as exc:
            raise ProviderError("The AI provider returned invalid JSON.") from exc

        if not isinstance(data, dict):
            raise ProviderError("The AI provider returned an unexpected response.")
        return data


class OllamaProvider(HttpChatProvider):
    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(timeout=settings.request_timeout, transport=transport)
        self.url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
        self.model = settings.ollama_model

    async def complete(self, messages: Sequence[Message]) -> str:
        data = await self.post(
            self.url,
            {
                "model": self.model,
                "messages": list(messages),
                "stream": False,
            },
            {},
        )
        try:
            content = data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ProviderError("Ollama returned no assistant message.") from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Ollama returned an empty assistant message.")
        return content.strip()


class OpenAICompatibleProvider(HttpChatProvider):
    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(timeout=settings.request_timeout, transport=transport)
        self.url = f"{settings.openai_base_url.rstrip('/')}/chat/completions"
        self.model = settings.openai_model
        self.api_key = settings.openai_api_key.get_secret_value()

    async def complete(self, messages: Sequence[Message]) -> str:
        if not self.api_key:
            raise ProviderError(
                "DJARVIS_OPENAI_API_KEY is required when DJARVIS_PROVIDER=openai."
            )

        data = await self.post(
            self.url,
            {
                "model": self.model,
                "messages": list(messages),
            },
            {"Authorization": f"Bearer {self.api_key}"},
        )
        try:
            content = data["choices"][0]["message"]["content"]
        except (IndexError, KeyError, TypeError) as exc:
            raise ProviderError("The OpenAI-compatible provider returned no reply.") from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("The OpenAI-compatible provider returned an empty reply.")
        return content.strip()


def create_provider(
    settings: Settings,
    transport: httpx.AsyncBaseTransport | None = None,
) -> ChatProvider:
    if settings.provider == "ollama":
        return OllamaProvider(settings, transport)
    if settings.provider == "openai":
        return OpenAICompatibleProvider(settings, transport)
    raise ValueError(f"Unsupported AI provider: {settings.provider}")

import httpx
import pytest

from djarvis.assistant import Assistant
from djarvis.config import Settings
from djarvis.providers import OllamaProvider, OpenAICompatibleProvider, ProviderError


@pytest.mark.asyncio
async def test_ollama_provider_returns_assistant_text():
    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        assert request.read()
        return httpx.Response(200, json={"message": {"content": "Здравствуйте"}})

    settings = Settings()
    provider = OllamaProvider(settings, httpx.MockTransport(handle))

    assert await provider.complete([{"role": "user", "content": "Привет"}]) == "Здравствуйте"


@pytest.mark.asyncio
async def test_openai_provider_requires_key():
    provider = OpenAICompatibleProvider(Settings(provider="openai"))

    with pytest.raises(ProviderError, match="DJARVIS_OPENAI_API_KEY"):
        await provider.complete([{"role": "user", "content": "hello"}])


@pytest.mark.asyncio
async def test_openai_compatible_provider_sends_auth_and_returns_text():
    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["Authorization"] == "Bearer test-secret"
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Hello from the provider"}}]},
        )

    settings = Settings(
        provider="openai",
        openai_api_key="test-secret",
        openai_base_url="https://api.example.com/v1",
    )
    provider = OpenAICompatibleProvider(settings, httpx.MockTransport(handle))

    answer = await provider.complete([{"role": "user", "content": "hello"}])

    assert answer == "Hello from the provider"


@pytest.mark.asyncio
async def test_assistant_bounds_history_and_adds_system_prompt():
    class FakeProvider:
        async def complete(self, messages):
            assert messages[0]["role"] == "system"
            assert messages[-1] == {"role": "user", "content": "latest"}
            assert len(messages) == 4
            return "answer"

    settings = Settings(max_history_messages=2)
    assistant = Assistant(FakeProvider(), settings)
    history = [
        {"role": "user", "content": "old"},
        {"role": "assistant", "content": "older"},
        {"role": "user", "content": "recent"},
    ]

    assert await assistant.reply(" latest ", history) == "answer"

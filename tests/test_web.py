import httpx
import pytest

from djarvis.config import Settings
from djarvis.providers import ProviderError
from djarvis.web import create_app


@pytest.mark.asyncio
async def test_chat_api_and_web_page():
    class FakeProvider:
        async def complete(self, messages):
            return f"Echo: {messages[-1]['content']}"

    app = create_app(Settings(), FakeProvider())
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        health = await client.get("/health")
        page = await client.get("/")
        favicon = await client.get("/favicon.svg")
        chat = await client.post("/api/chat", json={"message": "Hello"})

    assert health.json() == {"status": "ok", "provider": "ollama"}
    assert "DJARVIS CORE" in page.text
    assert favicon.status_code == 200
    assert "<svg" in favicon.text
    assert chat.json() == {"reply": "Echo: Hello"}


@pytest.mark.asyncio
async def test_dashboard_can_call_chat_api():
    app = create_app(Settings())
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.options(
            "/api/chat",
            headers={
                "Origin": "https://svyatoslav-33.github.io",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://svyatoslav-33.github.io"


@pytest.mark.asyncio
async def test_chat_api_reports_provider_errors():
    class BrokenProvider:
        async def complete(self, messages):
            raise ProviderError("provider unavailable")

    app = create_app(Settings(), BrokenProvider())
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post("/api/chat", json={"message": "Hello"})

    assert response.status_code == 502

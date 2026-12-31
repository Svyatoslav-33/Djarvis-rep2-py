from pathlib import Path
from typing import Literal

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from djarvis.assistant import Assistant, create_assistant
from djarvis.config import Settings, get_settings
from djarvis.providers import ChatProvider, ProviderError


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    reply: str


def create_app(
    settings: Settings | None = None,
    provider: ChatProvider | None = None,
) -> FastAPI:
    config = settings or get_settings()
    assistant = Assistant(provider or create_assistant(config).provider, config)
    app = FastAPI(
        title="Djarvis AI Assistant",
        description="Local-first AI chat with a CLI, web interface, and configurable providers.",
        version="0.1.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "https://svyatoslav-33.github.io",
        ],
        allow_origin_regex=r"https://[a-zA-Z0-9-]+\.github\.io",
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )
    app.state.assistant = assistant

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "provider": config.provider}

    @app.post("/api/chat", response_model=ChatResponse, tags=["chat"])
    async def chat(request: ChatRequest) -> ChatResponse:
        try:
            reply = await assistant.reply(
                request.message,
                [message.model_dump() for message in request.history],
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except ProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return ChatResponse(reply=reply)

    static_dir = Path(__file__).parent / "static"
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="web")
    return app


app = create_app()


def run() -> None:
    uvicorn.run("djarvis.web:app", host="127.0.0.1", port=8000)

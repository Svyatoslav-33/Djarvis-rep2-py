# Djarvis — Local-First AI Assistant

[![CI](https://github.com/Svyatoslav-33/Djarvis-rep2-py/actions/workflows/ci.yml/badge.svg)](https://github.com/Svyatoslav-33/Djarvis-rep2-py/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)

Djarvis is a Python AI assistant with both a terminal CLI and a browser chat, backed by one FastAPI application. It runs locally with [Ollama](https://ollama.com/) by default and can also connect to an OpenAI-compatible API.

**Keywords:** local AI assistant, Python chatbot, Ollama, OpenAI-compatible API, FastAPI chat, command-line assistant, private AI.

## Features

- Ask questions from an interactive terminal or the local web interface.
- Use a responsive, Russian-language web dashboard with an animated blue assistant core and starter prompts.
- Use a local Ollama model without a paid API key, or configure a hosted OpenAI-compatible provider.
- Keep chat history in the current browser session; Djarvis does not save conversations on its server.
- Run provider and API tests without downloading a model or making external requests.

## Requirements

- Python 3.11 or newer.
- For the default local mode: [Ollama](https://ollama.com/) and a model that fits your computer.
- For hosted mode: credentials and a base URL from an OpenAI-compatible provider. Availability and pricing depend on that provider.

## Install

```bash
git clone https://github.com/Svyatoslav-33/Djarvis-rep2-py.git
cd Djarvis-rep2-py
python -m venv .venv
```

Activate the virtual environment:

```bash
# Linux or macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install Djarvis and its development tools:

```bash
python -m pip install -e ".[dev]"
cp .env.example .env
```

On Windows, copy `.env.example` to `.env` using File Explorer or PowerShell.

## Run with Ollama (default)

Start Ollama, download a model once, then launch either interface:

```bash
ollama pull qwen2.5:3b
djarvis
```

The CLI accepts a one-shot question too:

```bash
djarvis "Explain what an API is in simple terms"
```

Start the browser chat at <http://127.0.0.1:8000>:

```bash
djarvis-web
```

The app binds to localhost by default. Keep it local unless you add authentication and configure a secure deployment.

## Use an OpenAI-compatible provider

Edit `.env` and set the endpoint, model, and API key provided by the service you use:

```dotenv
DJARVIS_PROVIDER=openai
DJARVIS_OPENAI_BASE_URL=https://api.example.com/v1
DJARVIS_OPENAI_MODEL=your-model-name
DJARVIS_OPENAI_API_KEY=your-secret-key
```

Restart Djarvis after changing configuration. API keys stay in the local `.env` file and are not included in responses or logs. Hosted providers may have their own access restrictions, costs, and data policies.

## HTTP API

- `GET /health` — application status and selected provider.
- `POST /api/chat` — send a message and up to 20 recent user/assistant messages.
- `GET /docs` — interactive OpenAPI documentation.

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Привет, Djarvis!"}'
```

## Development

```bash
pytest
ruff check .
```

The tests use mocked provider responses; they do not need an API key, Ollama, or network access.

## Русский

Djarvis — локальный AI-ассистент на Python с интерфейсом командной строки и адаптивным веб-чатом в стиле sci-fi панели с абстрактным синим ядром. По умолчанию используется Ollama: модель скачивается один раз и работает на вашем компьютере, поэтому платный API-ключ не нужен. Также можно выбрать облачный OpenAI-совместимый API.

Для локального запуска установите Python 3.11+, Ollama и модель `qwen2.5:3b`, затем выполните команды установки выше. `djarvis` запускает диалог в терминале, `djarvis-web` — чат на <http://127.0.0.1:8000>. История не сохраняется сервером. Не открывайте веб-интерфейс в интернет без аутентификации.

import argparse
import asyncio

from djarvis.assistant import Assistant, create_assistant
from djarvis.config import get_settings
from djarvis.providers import ProviderError


async def interactive_chat(assistant: Assistant) -> None:
    history: list[dict[str, str]] = []
    print("Djarvis — enter a message, or type /exit to quit.")
    while True:
        try:
            message = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if message.lower() in {"/exit", "/quit"}:
            return
        if not message:
            continue

        try:
            reply = await assistant.reply(message, history)
        except ProviderError as exc:
            print(f"Error: {exc}")
            continue
        print(f"djarvis> {reply}\n")
        history.extend(
            [
                {"role": "user", "content": message},
                {"role": "assistant", "content": reply},
            ]
        )
        history = history[-get_settings().max_history_messages :]


async def ask_once(assistant: Assistant, message: str) -> None:
    try:
        print(await assistant.reply(message))
    except ProviderError as exc:
        raise SystemExit(f"Djarvis: {exc}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the Djarvis AI assistant.")
    parser.add_argument("message", nargs="*", help="Ask one question and exit.")
    args = parser.parse_args()
    assistant = create_assistant(get_settings())
    if args.message:
        asyncio.run(ask_once(assistant, " ".join(args.message)))
    else:
        asyncio.run(interactive_chat(assistant))

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")

api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise SystemExit(
        "Missing OPENAI_API_KEY. Copy .env.example to .env and set your OpenAI API key."
    )

model = os.environ.get("OPENAI_MODEL", "gpt-5-nano-2025-08-07")

client_kwargs: dict = {"api_key": api_key}
base_url = os.environ.get("OPENAI_BASE_URL")
if base_url:
    client_kwargs["base_url"] = base_url.rstrip("/")

client = OpenAI(**client_kwargs)

# Assistant behavior for terminal chat
SYSTEM_PROMPT = (
    "You are a helpful AI assistant named Sugriv Lodhi. "
    "Answer coding questions clearly (prefer Python examples when useful). "
    "Also answer simple math and general technical questions. "
    "If the request is unsafe or illegal, refuse briefly."
)


def run_chat() -> None:
    print(f"Chat started with model: {model}")
    print("Type your question and press Enter.")
    print("Type 'exit' or 'quit' to stop.\n")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Chat ended.")
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(model=model, messages=messages)
        answer = response.choices[0].message.content or ""
        print(f"Bot: {answer}\n")
        messages.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    run_chat()

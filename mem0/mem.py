from openai import OpenAI
from mem0 import Memory
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

config = {
    "version": "v1.1",
    "embedder": {
        "provider": "openai",
        "config": {
            "api_key": os.getenv("OPENAI_API_KEY"),
            "model": "text-embedding-3-small",
        },
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": os.getenv("OPENAI_API_KEY"),
            "model": "gpt-4.1-mini",
        },
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
        },
    },
}

mem_client = Memory.from_config(config)

chat_history = []

while True:
    user_query = input("\nYou: ")

    if user_query.lower() in ["exit", "quit"]:
        break

    memories = mem_client.search(user_query, filters={"user_id": "user_1"})

    print("=" * 50)
    print(memories)
    print(type(memories))
    print("=" * 50)

    # Temporary safe conversion
    memory_text = "\n".join([str(mem) for mem in memories])

    system_prompt = f"""
You are a helpful assistant.

Here is what you know about the user:

{memory_text}

Use these memories only if relevant.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        *chat_history,
        {"role": "user", "content": user_query},
    ]

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages,
    )

    ai_response = response.choices[0].message.content

    print(f"\nAI: {ai_response}")

    chat_history.append({"role": "user", "content": user_query})

    chat_history.append({"role": "assistant", "content": ai_response})

    if len(chat_history) > 20:
        chat_history = chat_history[-20:]

    mem_client.add(user_query, user_id="user_1")

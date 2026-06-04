from openai import OpenAI
from mem0 import Memory
from dotenv import load_dotenv
from pathlib import Path
from neo4j import GraphDatabase
import hashlib
import os

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def require_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to mem0/.env.")
    return value


OPENAI_API_KEY = require_env("OPENAI_API_KEY")
NEO_CONNECTION_URL = os.getenv("NEO_CONNECTION_URL") or os.getenv(
    "NEW_CONNECTION_URL"
)
if not NEO_CONNECTION_URL:
    raise RuntimeError("Missing NEO_CONNECTION_URL. Add it to mem0/.env.")

NEO_USERNAME = require_env("NEO_USERNAME")
NEO_PASSWORD = require_env("NEO_PASSWORD")

client = OpenAI(api_key=OPENAI_API_KEY)
neo4j_driver = GraphDatabase.driver(
    NEO_CONNECTION_URL, auth=(NEO_USERNAME, NEO_PASSWORD)
)
neo4j_driver.verify_connectivity()


def memory_key(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def extract_added_memories(add_result):
    if not add_result:
        return []

    if isinstance(add_result, dict):
        memories = add_result.get("results") or add_result.get("memories") or []
    elif isinstance(add_result, list):
        memories = add_result
    else:
        return []

    added_memories = []
    for memory in memories:
        if not isinstance(memory, dict):
            continue

        text = memory.get("memory") or memory.get("text") or memory.get("content")
        if not text:
            continue

        added_memories.append(
            {
                "id": memory.get("id") or memory_key(text),
                "text": text,
                "event": memory.get("event") or "ADD",
            }
        )

    return added_memories


def sync_memories_to_neo4j(add_result, user_id):
    added_memories = extract_added_memories(add_result)
    if not added_memories:
        print("No new extracted memories to sync to Neo4j.")
        return

    with neo4j_driver.session() as session:
        for memory in added_memories:
            session.run(
                """
                MERGE (u:User {id: $user_id})
                MERGE (m:Memory {id: $memory_id})
                ON CREATE SET m.createdAt = datetime()
                SET m.text = $text,
                    m.event = $event,
                    m.updatedAt = datetime()
                MERGE (u)-[:HAS_MEMORY]->(m)
                """,
                user_id=user_id,
                memory_id=memory["id"],
                text=memory["text"],
                event=memory["event"],
            )

    print(f"Synced {len(added_memories)} memory node(s) to Neo4j.")

config = {
    "version": "v1.1",
    "embedder": {
        "provider": "openai",
        "config": {
            "api_key": OPENAI_API_KEY,
            "model": "text-embedding-3-small",
        },
    },
    "llm": {
        "provider": "openai",
        "config": {
            "api_key": OPENAI_API_KEY,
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

    add_result = mem_client.add(
        [
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": ai_response},
        ],
        user_id="user_1",
    )
    sync_memories_to_neo4j(add_result, user_id="user_1")

neo4j_driver.close()

import os
from pathlib import Path
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.mongodb import MongoDBSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

if not os.environ.get("OPENAI_API_KEY"):
    raise SystemExit("Missing OPENAI_API_KEY. Add it to .env (see .env.example).")

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


class State(TypedDict):
    messages: Annotated[list, add_messages]


llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)


def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


builder = StateGraph(State)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)


def main() -> None:
    config = {"configurable": {"thread_id": "user_897"}}

    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = builder.compile(checkpointer=checkpointer)

        result = graph.invoke(
            {"messages": [("user", "My name is Robo 2.O")]},
            config=config,
        )
        print("--- First turn ---")
        print(result)

        result = graph.invoke(
            {"messages": [("user", "What is my name?")]},
            config=config,
        )
        print("--- Second turn (memory test) ---")
        print(result)


if __name__ == "__main__":
    main()

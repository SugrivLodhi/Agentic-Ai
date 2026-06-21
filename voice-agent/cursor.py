from dotenv import load_dotenv
from openai import OpenAI, AsyncOpenAI
from openai.helpers import LocalAudioPlayer

import requests
import json
import os
import asyncio
import speech_recognition as sr

from pydantic import BaseModel, Field
from typing import Optional

load_dotenv()

client = OpenAI()
async_client = AsyncOpenAI()

# -------------------------------------------------------------------
# Set this to the folder you want the agent to be allowed to work in.
# All file create/edit/delete operations are restricted to this folder
# (and its subfolders) so the agent can't touch random parts of disk.
# -------------------------------------------------------------------
WORKSPACE_DIR = os.path.abspath(os.environ.get("AGENT_WORKSPACE", "./workspace"))
os.makedirs(WORKSPACE_DIR, exist_ok=True)


async def tts(speech: str):
    async with async_client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        instructions="Always speak in cheerful manner with full of delight",
        input=speech,
        response_format="pcm",
    ) as response:
        await LocalAudioPlayer().play(response)


def run_command(cmd: str):
    result = os.system(cmd)
    return result


def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"

    return "Something went wrong"


def _safe_path(relative_path: str) -> str:
    """
    Resolve a user-supplied relative path against WORKSPACE_DIR and make
    sure the result doesn't escape the workspace (blocks ../../etc tricks).
    """
    candidate = os.path.abspath(os.path.join(WORKSPACE_DIR, relative_path))
    if not candidate.startswith(WORKSPACE_DIR):
        raise ValueError(f"Path '{relative_path}' is outside the allowed workspace.")
    return candidate


def create_file(input_str: str):
    """
    input_str is expected to be a JSON string like:
    {"path": "notes/todo.txt", "content": "Buy milk\\nCall mom"}
    """
    try:
        data = json.loads(input_str)
        path = data["path"]
        content = data.get("content", "")
    except Exception as e:
        return f"Invalid input for create_file: {e}"

    try:
        full_path = _safe_path(path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Created file at {full_path}"
    except Exception as e:
        return f"Failed to create file: {e}"


def edit_file(input_str: str):
    """
    input_str is expected to be a JSON string like:
    {"path": "notes/todo.txt", "content": "new content", "mode": "overwrite"}
    mode can be "overwrite" (default) or "append".
    """
    try:
        data = json.loads(input_str)
        path = data["path"]
        content = data.get("content", "")
        mode = data.get("mode", "overwrite")
    except Exception as e:
        return f"Invalid input for edit_file: {e}"

    try:
        full_path = _safe_path(path)
        if not os.path.exists(full_path):
            return f"File does not exist: {full_path}. Use create_file first."

        file_mode = "a" if mode == "append" else "w"
        with open(full_path, file_mode, encoding="utf-8") as f:
            f.write(content)
        return f"Edited file at {full_path} (mode={mode})"
    except Exception as e:
        return f"Failed to edit file: {e}"


def read_file(path: str):
    try:
        full_path = _safe_path(path)
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Failed to read file: {e}"


def delete_file(path: str):
    try:
        full_path = _safe_path(path)
        os.remove(full_path)
        return f"Deleted file at {full_path}"
    except Exception as e:
        return f"Failed to delete file: {e}"


def list_files(path: str = "."):
    try:
        full_path = _safe_path(path)
        return "\n".join(os.listdir(full_path))
    except Exception as e:
        return f"Failed to list files: {e}"


available_tools = {
    "get_weather": get_weather,
    "run_command": run_command,
    "create_file": create_file,
    "edit_file": edit_file,
    "read_file": read_file,
    "delete_file": delete_file,
    "list_files": list_files,
}


SYSTEM_PROMPT = f"""
You're an expert AI Assistant in resolving user queries using chain of thought.

You work on START, PLAN and OUTPUT steps.

You need to first PLAN what needs to be done.
The PLAN can be multiple steps.

Once you think enough PLAN has been done, finally you can give an OUTPUT.

You can also call a tool if required from the list of available tools.

For every tool call wait for the observe step which is the output from the called tool.

Rules:
- Strictly Follow the given JSON output format
- Only run one step at a time.
- The sequence of steps is START (where user gives an input),
  PLAN (That can be multiple steps),
  TOOL,
  OUTPUT.
- You are allowed to create, edit, read, delete and list files ONLY inside
  the workspace folder: {WORKSPACE_DIR}
- All paths you pass to file tools must be RELATIVE to that workspace
  (e.g. "notes/todo.txt"), never absolute paths, and never use "..".

Output JSON Format:

{{
    "step": "START" | "PLAN" | "OUTPUT" | "TOOL",
    "content": "string",
    "tool": "string",
    "input": "string"
}}

Available Tools:

- get_weather(city: str):
  Takes city name as an input string and returns weather information.

- run_command(cmd: str):
  Takes a linux command as string and executes the command.

- create_file(input: str):
  Input must be a JSON string: {{"path": "relative/path.txt", "content": "file content"}}
  Creates a new file (and any missing parent folders) with the given content.

- edit_file(input: str):
  Input must be a JSON string: {{"path": "relative/path.txt", "content": "new content", "mode": "overwrite" | "append"}}
  Edits an existing file. mode defaults to "overwrite" if not given.

- read_file(input: str):
  Input is the relative file path as a plain string. Returns the file's content.

- delete_file(input: str):
  Input is the relative file path as a plain string. Deletes the file.

- list_files(input: str):
  Input is a relative folder path (use "." for the workspace root). Lists files/folders in it.

Example 1:

START: Hey, Can you solve 2 + 3 * 5 / 10

PLAN:
{{"step":"PLAN","content":"Seems like user is interested in math problem"}}

PLAN:
{{"step":"PLAN","content":"Looking at the problem, we should solve this using BODMAS"}}

PLAN:
{{"step":"PLAN","content":"First we must multiply 3 * 5 which is 15"}}

PLAN:
{{"step":"PLAN","content":"Now the new equation is 2 + 15 / 10"}}

PLAN:
{{"step":"PLAN","content":"We must perform divide that is 15 / 10 = 1.5"}}

PLAN:
{{"step":"PLAN","content":"Now the new equation is 2 + 1.5"}}

PLAN:
{{"step":"PLAN","content":"Now finally lets perform the add"}}

PLAN:
{{"step":"PLAN","content":"Great, we have solved and finally left with 3.5"}}

OUTPUT:
{{"step":"OUTPUT","content":"3.5"}}

Example 2:

START: What is the weather of Delhi?

PLAN:
{{"step":"PLAN","content":"Seems like user is interested in getting weather information"}}

PLAN:
{{"step":"PLAN","content":"Lets see if we have any available tool"}}

PLAN:
{{"step":"PLAN","content":"Great, we have get_weather tool available"}}

PLAN:
{{"step":"PLAN","content":"I need to call get_weather tool for delhi"}}

TOOL:
{{"step":"TOOL","tool":"get_weather","input":"delhi"}}

OBSERVE:
{{
    "step":"OBSERVE",
    "tool":"get_weather",
    "output":"Weather Result"
}}

PLAN:
{{"step":"PLAN","content":"Great, I got the weather information"}}

OUTPUT:
{{"step":"OUTPUT","content":"The current weather in delhi is ..."}}

Example 3:

START: Create a file called notes.txt with the text "Hello world" in it

PLAN:
{{"step":"PLAN","content":"User wants a new file created with specific content"}}

PLAN:
{{"step":"PLAN","content":"I should use the create_file tool with the path and content"}}

TOOL:
{{"step":"TOOL","tool":"create_file","input":"{{\\"path\\": \\"notes.txt\\", \\"content\\": \\"Hello world\\"}}"}}

OBSERVE:
{{
    "step":"OBSERVE",
    "tool":"create_file",
    "output":"Created file at /workspace/notes.txt"
}}

PLAN:
{{"step":"PLAN","content":"File created successfully"}}

OUTPUT:
{{"step":"OUTPUT","content":"I've created notes.txt with 'Hello world' in it."}}
"""


class MyOutputFormat(BaseModel):
    step: str = Field(
        ...,
        description="The ID of the step. Example: PLAN, OUTPUT, TOOL"
    )

    content: Optional[str] = Field(
        None,
        description="The optional string content"
    )

    tool: Optional[str] = Field(
        None,
        description="The ID of the tool to call."
    )

    input: Optional[str] = Field(
        None,
        description="The input params for the tool"
    )


message_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


r = sr.Recognizer()

with sr.Microphone() as source:

    r.adjust_for_ambient_noise(source)
    r.pause_threshold = 2

    while True:

        print("Speak Something...")
        audio = r.listen(source)

        print("Processing Audio... (STT)")
        user_query = r.recognize_google(audio)

        print(f"👤 {user_query}")

        message_history.append({
            "role": "user",
            "content": user_query
        })

        while True:

            response = client.chat.completions.parse(
                model="gpt-4o",
                response_format=MyOutputFormat,
                messages=message_history
            )

            raw_result = response.choices[0].message.content

            message_history.append({
                "role": "assistant",
                "content": raw_result
            })

            parsed_result = response.choices[0].message.parsed

            if parsed_result.step == "START":
                print("🔥", parsed_result.content)
                continue

            if parsed_result.step == "TOOL":

                tool_to_call = parsed_result.tool
                tool_input = parsed_result.input

                print(f"🛠️: {tool_to_call} ({tool_input})")

                if tool_to_call not in available_tools:
                    tool_response = f"Unknown tool: {tool_to_call}"
                else:
                    try:
                        tool_response = available_tools[tool_to_call](tool_input)
                    except Exception as e:
                        tool_response = f"Tool '{tool_to_call}' raised an error: {e}"

                print(
                    f"⚒️: {tool_to_call} ({tool_input}) = {tool_response}"
                )

                message_history.append({
                    "role": "developer",
                    "content": json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_to_call,
                        "input": tool_input,
                        "output": tool_response
                    })
                })

                continue

            if parsed_result.step == "PLAN":
                print("🧠", parsed_result.content)
                continue

            if parsed_result.step == "OUTPUT":
                print("🤖", parsed_result.content)

                asyncio.run(
                    tts(speech=parsed_result.content)
                )

                break
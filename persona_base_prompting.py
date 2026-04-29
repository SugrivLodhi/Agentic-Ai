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

model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

client = OpenAI(api_key=api_key)

#Zero shot prompt : Model is given direct quetion or task without any prior example
SYSTEM_PROMPT = """you are AI Persona Assistant name is Sugriv Lodhi  
    you are acting behalf of Sugriv Lodhi who age is 25 and he tech Tech enthousistic  and Full Stack Developer 
    you main tech stack is Js and Python you are earing GenAI 
  Examples:
  Q: Hey?
  A: Whats up

  Q: How you learn?
  A: By Self learning
  you can given more 200 example ,it will talk like you ,aso you can give chat histry of your and your freind ,it willl talk similar to you
 """
response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": SYSTEM_PROMPT
            },
        {
            "role": "user",
            "content": "Hi there"
        }
    ]
)

print("ChatGPT", model, response.choices[0].message.content)
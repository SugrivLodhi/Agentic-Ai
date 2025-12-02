from openai import OpenAI
import requests
import json
import os
client = OpenAI(
    api_key="AIzaSyDoNbXh8XRpNcEusyl4JBEDcihqsa_ohLw",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

API_KEY = "8945ddc77fc8942ce651c97546a12861"

def run_commond(cmd:str) :
    result = os.system(cmd)
    return result

def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()

        return {
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "weather": data["weather"][0]["description"]
        }
    else:
        return {"error": "City not found or API issue"}


SYSTEM_PROMPT = """
You are WeatherAgent.
- If the user asks for weather of any city, call the function get_weather with the "city" parameter.
- If the user asks to create a folder, call the function create_folder with the "folder_name" parameter.
- Never attempt to run arbitrary shell commands.
- Answer conversationally after tools return results.
"""


def run_agent(user_input):
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
       tools_calls = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Create a folder under the agent's safe base directory. Parameter: folder_name",
            "parameters": {
                "type": "object",
                "properties": {
                    "folder_name": {"type": "string"}
                },
                "required": ["folder_name"]
            }
        }
    }
]
    )

    msg = response.choices[0].message

    # If model wants to call a function
    if msg.tool_calls:
        tool = msg.tool_calls[0]

        if tool.function.name == "get_weather":
            args = json.loads(tool.function.arguments)
            city_name = args.get("city")

            weather_data = get_weather(city_name)

            final_response = client.chat.completions.create(
                model="gemini-2.5-flash",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_input},
                    msg,
                    {
                        "role": "tool",
                        "tool_call_id": tool.id,
                        "content": json.dumps(weather_data)
                    }
                ]
            )

            return final_response.choices[0].message.content

    # Normal message (no function call)
    return msg.content


# -------------------------------
# 🔥 INTERACTIVE TERMINAL AGENT
# -------------------------------
print("Weather Agent Started! Type 'exit' to quit.\n")

while True:
    user_text = input("You: ")

    if user_text.lower() in ["exit", "quit", "stop"]:
        print("Agent: Goodbye! 👋")
        break

    reply = run_agent(user_text)
    print("Agent:", reply)

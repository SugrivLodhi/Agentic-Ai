from dotenv import load_dotenv
import speech_recognition as sr
from openai import OpenAI

load_dotenv()
client = OpenAI()

def main():
    r = sr.Recognizer()  # Speech to Text

    with sr.Microphone() as source:  # Microphone Input
        r.adjust_for_ambient_noise(source)
        r.pause_threshold = 2

        print("Speak Something...")
        audio = r.listen(source)

        print("Processing Audio... (STT)")
        stt = r.recognize_google(audio)

        print("You Said:", stt)
        SYSTEM_PROMPT = """
You're an expert voice agent.
You are given the transcript of what the user has said using voice.

Respond naturally and conversationally because your response
will be converted into speech and played back to the user.
"""

    response = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": stt}
    ]
)

    ai_response = response.choices[0].message.content

    print("AI Response:", ai_response)


main()
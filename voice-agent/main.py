import asyncio
from dotenv import load_dotenv
import speech_recognition as sr
from openai import OpenAI, AsyncOpenAI
from openai.helpers import LocalAudioPlayer

load_dotenv()

client = OpenAI()
async_client = AsyncOpenAI()


async def tts(speech: str):
    async with async_client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        instructions="Always speak in cheerful manner with full of delight",
        input=speech,
        response_format="pcm",
    ) as response:
        await LocalAudioPlayer().play(response)


def main():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        r.pause_threshold = 2

        SYSTEM_PROMPT = f"""
        You're an expert voice agent. You are given the transcript of what the
        user has said using voice.

        You need to output as if you are a voice agent and whatever you say
        will be converted back to audio using AI and played back to the user.
        """

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        while True:
            print("Speak Something...")
            audio = r.listen(source)

            print("Processing Audio... (STT)")
            stt = r.recognize_google(audio)

            print("You Said:", stt)

            messages.append(
                {"role": "user", "content": stt}
            )

            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=messages
            )

            ai_response = response.choices[0].message.content

            print("AI Response:", ai_response)

            messages.append(
                {"role": "assistant", "content": ai_response}
            )

            asyncio.run(tts(ai_response))


main()
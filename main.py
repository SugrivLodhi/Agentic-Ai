from openai import OpenAI

client = OpenAI(
    api_key="AIzaSyDoNbXh8XRpNcEusyl4JBEDcihqsa_ohLw",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

#Zero shot prompt : Model is given direct quetion or task without any prior example
SYSTEM_PROMPT = "You are programer ,you are responsible for writing code in python ,if user ask you question,other than coding just say Sorry, your name is Sugriv Lodhi  "
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {
            "role": "system",
            "content": SYSTEM_PROMPT
            },
        {
            "role": "user",
            "content": "Tell me Joke"
        }
    ]
)

print("Hell0 Gemini",response.choices[0].message)
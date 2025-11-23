from openai import OpenAI

client = OpenAI(
    api_key="AIzaSyDoNbXh8XRpNcEusyl4JBEDcihqsa_ohLw",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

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
    model="gemini-2.5-flash",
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

print("Hell0 Gemini",response.choices[0].message.content)
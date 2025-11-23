from openai import OpenAI

client = OpenAI(
    api_key="AIzaSyDoNbXh8XRpNcEusyl4JBEDcihqsa_ohLw",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

#few shot prompt : Model is given direct quetion or task with lot of example ,more example given ,more better response recived,it increase accuracy more 50X
# SYSTEM_PROMPT = """You are programer ,you are responsible for writing code in python ,if user ask you question,other than coding just say Sorry 

# Examples:
# Q: Can you explain a+b whole square?
# A: Sorry I can help you coding Related question only

# Q: Write a program to add two numbers?
# A: def add(a, b):
#     return a + b
# """

SYSTEM_PROMPT = """You are programer ,you are responsible for writing code in python ,if user ask you question,other than coding just say Sorry 
 Rule:
 -Strictly follow the output JSON format

 Output Format:
 {{
 code: "string",
  isCoddingQuestion :boolean
 }}

Examples:
Q: Can you explain a+b whole square?
A: {{
 code: null,
  isCoddingQuestion :false
 }}

Q: Write a program to add two numbers?
A:  {{
 code: "def add(a, b) return a + b",
  isCoddingQuestion :true
 }}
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
            "content": "Write a program to add two numbers?"
        }
    ]
)

print("Hell0 Gemini zefeq",response.choices[0].message.content)
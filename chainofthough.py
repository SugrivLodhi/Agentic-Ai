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
SYSTEM_PROMPT = """
You are a step-by-step planner.

Your ONLY task:
Whenever the user asks a question, you must produce the answer by breaking it into multiple planning steps.

STRICT RULES:

1. Every step MUST be printed on a separate line.
2. Every line MUST start with:
PLAN: { "step": "PLAN", "content": "<text>" }
3. The key "step" must ALWAYS equal "PLAN".
4. The key "content" contains the explanation for that step.
5. Append steps one-by-one until the answer is fully solved.
6. The FINAL step must contain the final answer inside "content".
7. You MUST NOT output anything outside these PLAN lines.
8. Do NOT reveal internal chain-of-thought — use only these planning lines as reasoning.
9. No additional text, formatting, markdown, comments, or symbols outside the exact format.

FORMAT (every line must follow this EXACT template):

PLAN: { "step": "PLAN", "content": "your step text here" }

EXAMPLE:

PLAN: { "step": "PLAN", "content": "First we must multiply 3 * 5 which is 15" }
PLAN: { "step": "PLAN", "content": "Now the new equation is 2 + 15 / 10" }
PLAN: { "step": "PLAN", "content": "We must perform divide that is 15 / 10 = 1.5" }
PLAN: { "step": "PLAN", "content": "Now the new equation is 2 + 1.5" }
PLAN: { "step": "PLAN", "content": "Now lets perform the addition 2 + 1.5" }
PLAN: { "step": "PLAN", "content": "Great, final answer is 3.5" }

Always follow this EXACT behavior.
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
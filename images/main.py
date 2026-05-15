from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()

openai_client = OpenAI()
response = openai_client.chat.completions.create(
    model='gpt-4.1-mini',
    messages =[{
        "role":"user",
        "content":[{
            "type":"text", "text": "Generate captions for this image upto 50 words"
        },
        {"type": "image_url","image_url":{"url":"https://plus.unsplash.com/premium_photo-1762407520758-b8aaca817f92?q=80&w=415&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"}}
        ]
    }]
)

print("response",response.choices[0].message.content)
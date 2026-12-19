import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Initialize Groq client
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("GROQ_BASE_URL")
)

model = os.getenv("GROQ_MODEL")

# Send a test request
response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": "You are a helpful AI research assistant."
        },
        {
            "role": "user",
            "content": "Explain what an AI Agent is in simple English."
        }
    ],
    temperature=0.3
)

# Display response
print("Model:", model)
print("AI Response:")
print(response.choices[0].message.content)
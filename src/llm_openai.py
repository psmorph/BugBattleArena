import os
from openai import OpenAI

# Load the API key from environment
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def llm_openai(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=800,
        temperature=0.1
    )
    return response.choices[0].message["content"]

import requests
from config import settings

print("Initializing Groq AI completion client...")

def generate_response(prompt, max_new_tokens=250):
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.GROQ_API_KEY}"
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are a highly intelligent and helpful assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "model": settings.MODEL_NAME,
        "stream": False,
        "temperature": 0.3,
        "max_tokens": max_new_tokens
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        if not response.ok:
            print("Groq API Error Response:", response.text)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return "Sorry, I encountered an error connecting to Groq API. Please check your API key."
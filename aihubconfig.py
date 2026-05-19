from dotenv import load_dotenv
import requests
import os

load_dotenv()

def call_llm_api(prompt):
    url = os.getenv("AI_HUB_URL")
    api_key = os.getenv("AI_HUB_TOKEN")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gemma-4-31B-it",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, json=payload, headers=headers,verify=False)
    return response.json()["choices"][0]["message"]["content"]
import os
import requests
from config9.paths3 import track_used

def call_groq(prompt: str) -> str:
    track_used("ai_text6/groq_fetching6.py")
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return ""
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

import os
import requests
from config9.paths3 import track_used

def call_openrouter(prompt: str) -> str:
    track_used("ai_text6/openrouter_fetching9.py")
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return ""
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": "google/gemini-2.0-flash-001",
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

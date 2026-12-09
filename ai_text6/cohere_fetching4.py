import os
import requests
from config9.paths3 import track_used

def call_cohere(prompt: str) -> str:
    track_used("ai_text6/cohere_fetching4.py")
    api_key = os.getenv("COHERE_API_KEY", "").strip()
    if not api_key:
        return ""
    resp = requests.post(
        "https://api.cohere.com/v1/chat",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"message": prompt, "model": "command-r"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("text", "")

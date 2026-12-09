import os
import requests
from config9.paths3 import track_used

def call_gemini(prompt: str) -> str:
    track_used("ai_text6/gemini_fetching5.py")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return ""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    resp = requests.post(url, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]

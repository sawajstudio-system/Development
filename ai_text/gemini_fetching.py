import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}",
            json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"maxOutputTokens": max_tokens}},
            timeout=30,
        )
        if r.status_code == 200:
            track_used("ai_text/gemini_fetching.py")
            return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        pass
    return None

import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    key = (os.getenv("COHERE_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.post(
            "https://api.cohere.com/v2/chat",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": "command-r-plus", "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens},
            timeout=30,
        )
        if r.status_code == 200:
            track_used("ai_text/cohere_fetching.py")
            return r.json()["message"]["content"][0]["text"].strip()
    except Exception:
        pass
    return None

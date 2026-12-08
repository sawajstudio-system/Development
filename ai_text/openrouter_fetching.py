import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    key = (os.getenv("OPENROUTER_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens},
            timeout=30,
        )
        if r.status_code == 200:
            track_used("ai_text/openrouter_fetching.py")
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        pass
    return None

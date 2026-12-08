import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    key = (os.getenv("HUGGINGFACE_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.post(
            "https://api-inference.huggingface.co/models/Qwen/Qwen2.5-7B-Instruct",
            headers={"Authorization": f"Bearer {key}"},
            json={"inputs": prompt, "parameters": {"max_new_tokens": max_tokens, "return_full_text": False}},
            timeout=30,
        )
        if r.status_code == 200 and isinstance(r.json(), list):
            track_used("ai_text/huggingface_fetching.py")
            return str(r.json()[0].get("generated_text", "")).strip()
    except Exception:
        pass
    return None

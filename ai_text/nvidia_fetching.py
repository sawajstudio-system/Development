import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    key = (os.getenv("NVIDIA_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": "nvidia/llama-3.1-nemotron-70b-instruct", "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens},
            timeout=30,
        )
        if r.status_code == 200:
            track_used("ai_text/nvidia_fetching.py")
            return r.json()["choices"][0]["message"].get("content", "").strip()
    except Exception:
        pass
    return None

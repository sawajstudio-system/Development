import os
import requests
from config9.paths3 import track_used

def call_nvidia(prompt: str) -> str:
    track_used("ai_text6/nvidia_fetching8.py")
    api_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if not api_key:
        return ""
    resp = requests.post(
        "https://integrate.api.nvidia.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": "meta/llama-3.1-70b-instruct",
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

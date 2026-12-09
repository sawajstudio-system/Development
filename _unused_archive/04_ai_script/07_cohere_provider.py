import os
import requests


def generate_with_cohere(prompt: str) -> str | None:
    key = (os.getenv("COHERE_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.post(
        "https://api.cohere.com/v2/chat",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "command-r-plus", "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"][0]["text"].strip()

import os
import requests


def generate_with_nvidia(prompt: str) -> str | None:
    key = (os.getenv("NVIDIA_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.post(
        "https://integrate.api.nvidia.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "nvidia/llama-3.1-nemotron-70b-instruct", "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"].get("content", "").strip()

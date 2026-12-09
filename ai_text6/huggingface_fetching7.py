import os
import requests
from config9.paths3 import track_used

def call_huggingface(prompt: str) -> str:
    track_used("ai_text6/huggingface_fetching7.py")
    api_key = os.getenv("HUGGINGFACE_API_KEY", "").strip()
    if not api_key:
        return ""
    resp = requests.post(
        "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"inputs": prompt},
        timeout=30,
    )
    resp.raise_for_status()
    result = resp.json()
    if isinstance(result, list) and result:
        return result[0].get("generated_text", "")
    return ""

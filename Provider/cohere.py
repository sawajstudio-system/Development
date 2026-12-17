"""Provider: Cohere chat text generator."""
import json
import os
import urllib.request


def generate_text(prompt: str, model: str = "command-r-plus") -> str:
    key = (os.getenv("COHERE_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("COHERE_API_KEY not set")
    url = "https://api.cohere.com/v2/chat"
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = ((data.get("message") or {}).get("content") or [])
    return "".join(item.get("text", "") for item in content if isinstance(item, dict)).strip()


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_text(prompt, model=kwargs.get("model", "command-r-plus"))

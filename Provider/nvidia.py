"""Provider: NVIDIA NIM chat completions helper."""
import json
import os
import urllib.request


def generate_text(prompt: str, model: str = "meta/llama-3.3-70b-instruct") -> str:
    key = (os.getenv("NVIDIA_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("NVIDIA_API_KEY not set")
    url = "https://integrate.api.nvidia.com/v1/chat/completions"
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
    return (data.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_text(prompt, model=kwargs.get("model", "meta/llama-3.3-70b-instruct"))

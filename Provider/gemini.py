import json, os, urllib.request

def generate_text(prompt: str, model: str = "gemini-2.5-flash") -> str:
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY not set")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            return ""
        parts = ((candidates[0].get("content") or {}).get("parts") or [])
        return "".join(p.get("text", "") for p in parts).strip()

def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "")
    return generate_text(prompt, model=kwargs.get("model", "gemini-2.5-flash"))

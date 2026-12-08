import os, requests
from config.paths import track_used

def fetch_ai(prompt: str, max_tokens: int = 500):
    acc = (os.getenv("CLOUDFLARE_ACCOUNT_ID") or "").strip()
    tok = (os.getenv("CLOUDFLARE_API_TOKEN") or "").strip()
    if not acc or not tok:
        return None
    try:
        r = requests.post(
            f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast",
            headers={"Authorization": f"Bearer {tok}"},
            json={"messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens},
            timeout=30,
        )
        if r.status_code == 200:
            track_used("ai_text/cloudflare_fetching.py")
            return r.json().get("result", {}).get("response", "").strip()
    except Exception:
        pass
    return None

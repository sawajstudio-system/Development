import os
import requests
from config9.paths3 import track_used

def call_cloudflare(prompt: str) -> str:
    track_used("ai_text6/cloudflare_fetching3.py")
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if not account_id or not token:
        return ""
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/meta/llama-3.1-8b-instruct"
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json={"prompt": prompt},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("result", {}).get("response", "")

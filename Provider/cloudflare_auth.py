"""Provider: Cloudflare Workers AI / R2 auth helper."""
import os


def get_cloudflare_config() -> dict:
    account_id = (os.getenv("CF_ACCOUNT_ID") or os.getenv("CLOUDFLARE_ACCOUNT_ID") or "").strip()
    token = (os.getenv("CF_API_TOKEN") or os.getenv("CLOUDFLARE_API_TOKEN") or "").strip()
    return {"account_id": account_id, "configured": bool(account_id and token), "token": token}


def run(*args, **kwargs):
    return get_cloudflare_config()

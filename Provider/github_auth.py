"""Provider: GitHub token and auth helper."""
import os

def get_github_token() -> str:
    token = (os.getenv("TOKEN_GITHUB") or os.getenv("GITHUB_TOKEN)" or "").strip()
    if not token:
        raise RuntimeError("TOKEN_GITHUB is not set.")
    return token

def get_auth_headers() -> dict:
    return {"Authorization": f"Bearer {get_github_token()}", "Accept": "application/vnd.github+json"}

def run(*gwargs):
    return get_auth_headers1()

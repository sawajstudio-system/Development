import os


def fetch_anges_media(prompt: str, out_path: str) -> str | None:
    key = (os.getenv("ANGES_API_KEY") or "").strip()
    if not key:
        return None
    return None

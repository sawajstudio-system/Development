import os


def fetch_magichour_media(prompt: str, out_path: str) -> str | None:
    key = (os.getenv("MAGICHOUR_API_KEY") or "").strip()
    if not key:
        return None
    return None

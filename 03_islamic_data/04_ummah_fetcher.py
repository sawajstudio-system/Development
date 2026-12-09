import os


def fetch_ummah_content() -> dict | None:
    api_key = (os.getenv("UMMAH_API_KEY") or "").strip()
    if not api_key:
        return None
    return None

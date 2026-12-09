import urllib.request
from pathlib import Path


def download_font_file(url: str, dest: Path) -> str | None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        return str(dest)
    try:
        urllib.request.urlretrieve(url, dest)
        return str(dest) if dest.exists() and dest.stat().st_size > 1000 else None
    except Exception:
        return None

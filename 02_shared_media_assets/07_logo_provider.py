from pathlib import Path


def get_logo_path(logos_dir: Path = Path("02_shared_media_assets/logos")) -> str | None:
    for candidate in ("logo.png", "sawaj_logo.png"):
        p = logos_dir / candidate
        if p.exists():
            return str(p)
    return None

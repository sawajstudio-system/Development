"""Provider: Local sticker asset lookup."""
from pathlib import Path


def resolve_sticker(name: str = "star", pack: str = "lucide_icons") -> str | None:
    clean = (name or "star").strip()
    base = Path("Asset/Sticker_download") / pack
    for ext in (".svg", ".png"):
        p = base / f"{clean}{ext}"
        if p.is_file():
            return str(p)
        p_sticker = base / f"sticker_{clean}{ext}"
        if p_sticker.is_file():
            return str(p_sticker)
    return None


def run(*args, **kwargs):
    return resolve_sticker(name=kwargs.get("name") or (args[0] if args else "star"), pack=kwargs.get("pack", "lucide_icons"))

from pathlib import Path

def resolve_emoji(code_hex: str, pack: str = "openmoji_72x72") -> str | None:
    clean = (code_hex or "").strip().lstrip("uU+").lower()
    base = Path("Asset/Emoji_download") / pack
    for candidate in (base / f"{clean.upper()}.png", base / f"{clean.lower()}.png"):
        if candidate.is_file():
            return str(candidate)
    return None

def run(*args, **kwargs):
    code_hex = kwargs.get("code_hex") or (args[0] if args else "2728")
    return resolve_emoji(code_hex=code_hex, pack=kwargs.get("pack", "openmoji_72x72"))

from pathlib import Path


def resolve_emoji_path(emoji_name: str, emojis_dir: Path = Path("02_shared_media_assets/emojis")) -> str | None:
    target = emojis_dir / f"{emoji_name}.png"
    return str(target) if target.exists() else None

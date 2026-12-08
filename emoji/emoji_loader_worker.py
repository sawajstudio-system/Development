from config.paths import EMOJI_DIR, track_used

def get_emoji_path(name: str) -> str | None:
    track_used("emoji/emoji_loader_worker.py")
    clean = (name or "").strip().lower()
    if not clean:
        return None
    p = EMOJI_DIR / f"{clean}.png"
    return str(p) if p.exists() else None

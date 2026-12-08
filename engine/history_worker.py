import json
from config.paths import ENGINE_DIR, track_used

HISTORY_FILE = ENGINE_DIR / "state" / "used_history.json"

def _load():
    track_used("engine/history_worker.py")
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"videos": [], "hadiths": []}

def is_video_used(uid: str) -> bool:
    return uid in _load().get("videos", [])

def mark_video_used(uid: str):
    s = _load()
    s.setdefault("videos", []).append(uid)
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(s, indent=2), encoding="utf-8")

def is_hadith_used(uid: str) -> bool:
    return uid in _load().get("hadiths", [])

def mark_hadith_used(uid: str):
    s = _load()
    s.setdefault("hadiths", []).append(uid)
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(s, indent=2), encoding="utf-8")

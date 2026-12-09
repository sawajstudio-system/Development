import json
from config9.paths3 import HISTORY_FILE, track_used

def load_used_ids() -> set:
    track_used("engine12/history_worker6.py")
    if not HISTORY_FILE.exists():
        return set()
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return set(data.get("used_ids", []))
    except Exception:
        return set()

def save_used_id(item_id: str) -> None:
    track_used("engine12/history_worker6.py")
    used = list(load_used_ids())
    if item_id and item_id not in used:
        used.append(item_id)
    HISTORY_FILE.write_text(json.dumps({"used_ids": used[-500:]}, indent=2), encoding="utf-8")

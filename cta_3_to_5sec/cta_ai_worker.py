import yaml
from config.paths import CONFIG_DIR, track_used

def get_cta_config() -> dict:
    track_used("cta_3_to_5sec/cta_ai_worker.py")
    cfg_path = CONFIG_DIR / "config.yml"
    root = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    cta = (root or {}).get("cta") or {}
    return {
        "enabled": bool(cta.get("enabled", True)),
        "duration_sec": round(max(2.5, min(5.0, float(cta.get("duration_sec", 3.0)))), 2),
        "headline": str(cta.get("headline") or "Like • Subscribe • Comment • Follow").strip(),
        "buttons": cta.get("buttons") or [
            {"label": "LIKE", "color": "#4ADE80"},
            {"label": "SUBSCRIBE", "color": "#F87171"},
            {"label": "COMMENT", "color": "#38BDF8"},
            {"label": "FOLLOW", "color": "#FACC15"},
        ],
    }

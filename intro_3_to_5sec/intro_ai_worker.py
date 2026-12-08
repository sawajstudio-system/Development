import yaml
from config.paths import CONFIG_DIR, track_used
from islamic_data.hijri_date_fetching import get_hijri_date

def load_root_yaml() -> dict:
    cfg = CONFIG_DIR / "config.yml"
    if cfg.exists():
        track_used("config/config.yml")
        return yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
    return {}

def get_intro_config() -> dict:
    track_used("intro_3_to_5sec/intro_ai_worker.py")
    root = load_root_yaml()
    studio = root.get("studio") or {}
    cfg = root.get("intro") or {}
    return {
        "enabled": bool(cfg.get("enabled", True)),
        "duration_sec": round(max(3.0, min(5.0, float(cfg.get("duration_sec", 3.0)))), 2),
        "studio_name": str(studio.get("name") or "SAWAJ STUDIO").strip().upper(),
        "smoke_particles": bool(cfg.get("smoke_particles", True)),
    }

def build_intro_metadata(hadith: dict | None = None, hijri_str: str | None = None) -> dict:
    cfg = get_intro_config()
    h_data = hadith or {}
    hijri = (hijri_str or "").strip() or (get_hijri_date() or {}).get("hijri", "Islamic Date")
    raw_num = str(h_data.get("number") or "1").strip()
    return {
        "studio_name": cfg["studio_name"],
        "islamic_date": hijri,
        "hadis_name": str(h_data.get("book") or "Sahih al-Bukhari").strip(),
        "hadis_number": f"Hadis Number {raw_num}" if raw_num.isdigit() else raw_num,
    }

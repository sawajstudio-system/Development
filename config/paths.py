from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT_DIR / "config"
ARABIC_DIR = ROOT_DIR / "arabic"
ENGLISH_DIR = ROOT_DIR / "english"
HINDI_DIR = ROOT_DIR / "hindi"
LOGO_DIR = ROOT_DIR / "logo"
EMOJI_DIR = ROOT_DIR / "emoji"
COLOR_DIR = ROOT_DIR / "color"
ENGINE_DIR = ROOT_DIR / "engine"
TEMP_DIR = ENGINE_DIR / "temp"
LOGS_DIR = ENGINE_DIR / "logs"

def track_used(rel_path: str):
    try:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_file = LOGS_DIR / "used_files.log"
        existing = set(log_file.read_text(encoding="utf-8").splitlines()) if log_file.exists() else set()
        if rel_path not in existing:
            with log_file.open("a", encoding="utf-8") as f:
                f.write(rel_path + "\n")
    except Exception:
        pass

def ensure_runtime_dirs():
    for d in (TEMP_DIR, LOGS_DIR, ARABIC_DIR, ENGLISH_DIR, HINDI_DIR, EMOJI_DIR, LOGO_DIR):
        d.mkdir(parents=True, exist_ok=True)
    track_used("config/paths.py")

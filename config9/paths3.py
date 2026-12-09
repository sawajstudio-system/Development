from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "engine12"
TEMP_DIR = ENGINE_DIR / "temp"
LOG_DIR = ENGINE_DIR / "logs"
STATE_DIR = ENGINE_DIR / "state12.1"
FONTS_DIR = ROOT_DIR / "fonts"
USED_LOG = LOG_DIR / "used_files.log"
HISTORY_FILE = STATE_DIR / "used_history1.json"

for folder in (TEMP_DIR, LOG_DIR, STATE_DIR, FONTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

def track_used(rel_path: str) -> None:
    try:
        USED_LOG.parent.mkdir(parents=True, exist_ok=True)
        existing = set()
        if USED_LOG.exists():
            existing = {
                line.strip()
                for line in USED_LOG.read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
        normalized = rel_path.replace("\\", "/").lstrip("./")
        if normalized and normalized not in existing:
            with USED_LOG.open("a", encoding="utf-8") as handle:
                handle.write(normalized + "\n")
    except Exception:
        pass

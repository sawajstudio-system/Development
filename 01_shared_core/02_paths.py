from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "09_render_engine"
TEMP_DIR = ENGINE_DIR / "temp"
LOGS_DIR = ENGINE_DIR / "logs"
STATE_DIR = ENGINE_DIR / "state"
ASSETS_DIR = ROOT_DIR / "02_shared_media_assets"
FONTS_DIR = ASSETS_DIR / "fonts"
EMOJIS_DIR = ASSETS_DIR / "emojis"
LOGOS_DIR = ASSETS_DIR / "logos"
USED_LOG = LOGS_DIR / "used_files.log"
HISTORY_FILE = STATE_DIR / "used_history.json"

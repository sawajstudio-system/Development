from 01_shared_core.02_paths import TEMP_DIR, LOGS_DIR, STATE_DIR, FONTS_DIR, EMOJIS_DIR, LOGOS_DIR


def ensure_runtime_dirs() -> None:
    for folder in (TEMP_DIR, LOGS_DIR, STATE_DIR, FONTS_DIR, EMOJIS_DIR, LOGOS_DIR):
        folder.mkdir(parents=True, exist_ok=True)

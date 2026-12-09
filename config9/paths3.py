from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT_DIR / 'config9'
ARABIC_DIR = ROOT_DIR / 'arabic7'
ENGLISH_DIR = ROOT_DIR / 'english13'
HINDI_DIR = ROOT_DIR / 'hindi16'
LOGO_DIR = ROOT_DIR / 'logo19'
EMOJI_DIR = ROOT_DIR / 'emoji11'
COLOR_DIR = ROOT_DIR / 'color8'
ENGINE_DIR = ROOT_DIR / 'engine12'
TEMP_DIR = ENGINE_DIR / 'temp'
LOGS_DIR = ENGINE_DIR / 'logs'

def track_used(rel_path: str):
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    with (LOGS_DIR / 'used_files.log').open('a', encoding='utf-8') as f:
        f.write(rel_path + '\n')

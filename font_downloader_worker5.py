from config9.paths3 import ARABIC_DIR, ENGLISH_DIR, HINDI_DIR, track_used

def download_all_fonts():
    track_used('font_downloader_worker5.py')
    for d in (ARABIC_DIR, ENGLISH_DIR, HINDI_DIR):
        d.mkdir(parents=True, exist_ok=True)
    return True

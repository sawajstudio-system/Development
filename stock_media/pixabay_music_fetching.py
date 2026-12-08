from config.paths import track_used
from stock_media.freesound_fetching import fetch_freesound_music

def fetch_music(duration: float, output_path: str):
    track_used("stock_media/pixabay_music_fetching.py")
    return fetch_freesound_music(duration, output_path)

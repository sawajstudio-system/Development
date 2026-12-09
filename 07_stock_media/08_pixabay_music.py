from 07_stock_media.07_freesound_audio import fetch_freesound_music


def fetch_pixabay_music(duration: float, out_path: str) -> str | None:
    return fetch_freesound_music(duration, out_path)

from modules.video_fetching import fetch_background_video
def build_intro(out_path: str, width: int = 1080, height: int = 1920, duration: int = 3) -> str:
    return fetch_background_video("intro", out_path, width, height, duration)

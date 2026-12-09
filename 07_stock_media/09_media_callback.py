from 01_shared_core.05_callback_runner import run_callback_chain
from 07_stock_media.01_pexels_video import fetch_pexels_video
from 07_stock_media.02_pixabay_video import fetch_pixabay_video
from 07_stock_media.04_coverr_video import fetch_coverr_video
from 07_stock_media.03_pollinations_image import fetch_pollinations_image


def fetch_bg_media_with_callback(query: str, out_path: str, orientation: str = "portrait") -> str | None:
    return run_callback_chain(
        [
            lambda: fetch_pexels_video(query, out_path, orientation),
            lambda: fetch_pixabay_video(query, out_path, orientation),
            lambda: fetch_coverr_video(query, out_path),
            lambda: fetch_pollinations_image(query, out_path),
        ]
    )

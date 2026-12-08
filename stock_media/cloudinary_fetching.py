import os
from config.paths import track_used

def fetch_cloudinary_asset(query: str) -> str | None:
    track_used("stock_media/cloudinary_fetching.py")
    if not (os.getenv("CLOUDINARY_CLOUD_NAME") and os.getenv("CLOUDINARY_API_KEY") and os.getenv("CLOUDINARY_API_SECRET")):
        return None
    return None

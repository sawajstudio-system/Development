import os
from config.paths import track_used

track_used("config/settings.py")
APP_NAME = "Sawaj Studio"
TIMEZONE = "Asia/Kolkata"
DEFAULT_LANG = "trilingual"
DEFAULT_VOICE_LANG = "hindi"
SEND_TELEGRAM = os.getenv("SEND_TELEGRAM", "true").strip().lower() == "true"

MODE_SPECS = {
    "long": {"width": 1920, "height": 1080, "fps": 24, "crf": 22, "min_sec": 180.0, "max_sec": 600.0},
    "short": {"width": 1080, "height": 1920, "fps": 24, "crf": 22, "min_sec": 60.0, "max_sec": 120.0},
    "story": {"width": 1080, "height": 1920, "fps": 24, "crf": 22, "min_sec": 50.0, "max_sec": 55.0},
}

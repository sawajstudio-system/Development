import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
TMP_OUT_DIR = Path(os.getenv("SAWAJ_OUT_DIR", "/tmp/sawaj_out"))

ANGES_API_KEY = os.getenv("ANGES_API_KEY", "").strip()
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
COHERE_API_KEY = os.getenv("COHERE_API_KEY", "").strip()
COVERR_API_KEY = os.getenv("COVERR_API_KEY", "").strip()
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "").strip()
FREESOUND_API_KEY = os.getenv("FREESOUND_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
MAGICHHOUR_API_KEY = os.getenv("MAGICHHOUR_API_KEY", "").strip()
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "").strip()
POLLINATIONS_API_KEY = os.getenv("POLLINATIONS_API_KEY", "").strip()
TANVO_API_KEY = os.getenv("TANVO_API_KEY", "").strip()
UMMAH_API_KEY = os.getenv("UMMAH_API_KEY", "").strip()

GDRIVE_CLIENT_ID = os.getenv("GDRIVE_CLIENT_ID", "").strip()
GDRIVE_CLIENT_SECRET = os.getenv("GDRIVE_CLIENT_SECRET", "").strip()
GDRIVE_REFRESH_TOKEN = os.getenv("GDRIVE_REFRESH_TOKEN", "").strip()

FINAL_VIDEOS_GDRIVE_F_LONG_VIDEOS_ID = os.getenv("FINAL_VIDEOS_GDRIVE_F_LONG_VIDEOS_ID", "").strip()
FINAL_VIDEOS_GDRIVE_F_SHORT_VIDEOS_ID = os.getenv("FINAL_VIDEOS_GDRIVE_F_SHORT_VIDEOS_ID", "").strip()
FINAL_VIDEOS_GDRIVE_F_STORY_VIDEOS_ID = os.getenv("FINAL_VIDEOS_GDRIVE_F_STORY_VIDEOS_ID", "").strip()

VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID = os.getenv("VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID", "").strip()
VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID = os.getenv("VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID", "").strip()
VIDEO_RENDER_GDRIVE_F_OUTRO_VIDEOS_ID = os.getenv("VIDEO_RENDER_GDRIVE_F_OUTRO_VIDEOS_ID", "").strip()

QF_CLIENT_ID = os.getenv("QF_CLIENT_ID", "").strip()
QF_CLIENT_SECRET = os.getenv("QF_CLIENT_SECRET", "").strip()
QF_ENV = os.getenv("QF_ENV", "").strip()
TOKEN_GITHUB = os.getenv("TOKEN_GITHUB", "").strip()

TELEGRAM_API_REPORT_CHAT_ID = os.getenv("TELEGRAM_API_REPORT_CHAT_ID", "").strip()
TELEGRAM_API_REPORT_TOKEN = os.getenv("TELEGRAM_API_REPORT_TOKEN", "").strip()

BRAND_TEXT = os.getenv("BRAND_TEXT", "Sawajstudio").strip()
VIDEO_LANG = os.getenv("VIDEO_LANG", "urdu-hindi").strip()
HADEES_COUNT = int(os.getenv("HADEES_COUNT", "5") or "5")
LOCKED_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

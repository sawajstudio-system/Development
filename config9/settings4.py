import os

SETTINGS = {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "hindi_voice": os.getenv("HINDI_TTS_VOICE", "hi-IN-MadhurNeural"),
    "default_ai_provider": "gemini",
    "brand_name": "Sawaj Studio",
    "cta_handle": "@SawajStudio",
}

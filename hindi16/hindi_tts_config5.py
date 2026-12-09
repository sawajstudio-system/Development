from config9.paths3 import track_used

def get_hindi_voice_settings() -> dict:
    track_used("hindi16/hindi_tts_config5.py")
    return {"voice": "hi-IN-MadhurNeural", "rate": "+0%", "pitch": "+0Hz"}

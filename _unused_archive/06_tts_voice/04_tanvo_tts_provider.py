import os


def synth_tanvo_tts(text: str, out_path: str) -> str | None:
    key = (os.getenv("TANVO_API_KEY") or "").strip()
    if not key:
        return None
    return None

import asyncio
import edge_tts
from config9.paths3 import track_used

async def _save_edge_audio(text: str, out_path: str, voice: str) -> None:
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(out_path)

def generate_edge_tts(text: str, out_path: str, voice: str = "hi-IN-MadhurNeural") -> bool:
    track_used("tts_voice25/edge_tts_fetching2.py")
    try:
        asyncio.run(_save_edge_audio(text, out_path, voice))
        return True
    except Exception:
        return False

import asyncio
import edge_tts
from config9.paths3 import TEMP_DIR
def synthesize_online(script, language="hi", mode="story", offline_allowed=False):
    text = script.get("hindi_narration", "इस्लामी वीडियो")
    out_path = TEMP_DIR / "voiceover.mp3"
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))
    asyncio.run(_synth())
    return str(out_path)

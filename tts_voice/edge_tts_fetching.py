import asyncio, edge_tts
from pathlib import Path
from config.paths import track_used
from tts_voice.tts_base import clean_tts_text

def synth_edge_tts(text: str, output_path: str, voice: str = "hi-IN-SwaraNeural"):
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        async def _run():
            await edge_tts.Communicate(clean_tts_text(text), voice).save(output_path)
        asyncio.run(_run())
        if Path(output_path).exists() and Path(output_path).stat().st_size > 1000:
            track_used("tts_voice/edge_tts_fetching.py")
            return output_path
    except Exception:
        pass
    return None

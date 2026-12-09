import asyncio
from pathlib import Path
import edge_tts
from 06_tts_voice.01_tts_text_cleaner import clean_tts_text


def synth_edge_tts(text: str, out_path: str, voice: str = "hi-IN-MadhurNeural") -> str | None:
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    async def _save() -> None:
        comm = edge_tts.Communicate(clean_tts_text(text), voice)
        await comm.save(str(target))
    asyncio.run(_save())
    return str(target) if target.exists() and target.stat().st_size > 1000 else None

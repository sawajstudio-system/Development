from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import edge_tts

logger = logging.getLogger(__name__)


async def _synth_async(text: str, voice: str, out_file: Path, rate: str = "+0%", volume: str = "+0%") -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, volume=volume)
    await communicate.save(str(out_file))


def fetch_edge_tts(
    text: str,
    out_path: str | Path,
    voice: str = "en-US-AriaNeural",
    rate: str = "+0%",
    volume: str = "+0%",
    min_bytes: int = 1024,
) -> bool:
    """Synthesize speech via Edge TTS and verify non-empty MP3 output."""
    clean_text = (text or "").strip()
    if not clean_text:
        logger.warning("Empty text passed to fetch_edge_tts")
        return False

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        try:
  target.unlink()
        except OSError:
  pass

    try:
        loop = asyncio.new_event_loop()
        try:
  loop.run_until_complete(_synth_async(clean_text, voice, target, rate=rate, volume=volume))
        finally:
  loop.close()
    except Exception as exc:
        logger.error("Edge TTS failed for voice=%s: %s", voice, exc)
        return False

    if not target.is_file() or target.stat().st_size < min_bytes:
        logger.error("Edge TTS output missing or too small: %s", target)
        return False

    return True


synthesize_speech = fetch_edge_tts

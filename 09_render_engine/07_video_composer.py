from pathlib import Path
from 01_shared_core.03_runtime_dirs import ensure_runtime_dirs
from 01_shared_core.07_mode_config import get_mode_config
from 03_islamic_data.06_content_callback import fetch_next_content
from 05_languages.09_hindi_translator import to_hindi
from 05_languages.03_arabic_translator import to_arabic
from 05_languages.11_trilingual_aligner import align_three_languages
from 06_tts_voice.06_tts_callback import synthesize_voice_with_callback
from 09_render_engine.01_audio_duration import probe_audio_duration
from 07_stock_media.09_media_callback import fetch_bg_media_with_callback
from 09_render_engine.06_render_callback import render_with_callback


def compose_mode_video(mode: str, temp_dir: Path) -> dict:
    ensure_runtime_dirs()
    cfg = get_mode_config(mode)
    item = fetch_next_content()
    en_txt = item.get("english", "The reward of deeds depends upon intentions.")
    hi_txt = to_hindi(en_txt)
    ar_txt = item.get("arabic") or to_arabic(en_txt)
    chunks = align_three_languages(ar_txt, hi_txt, en_txt)
    narration = "। ".join(row[1] for row in chunks)

    voice_path = synthesize_voice_with_callback(narration, str(temp_dir / f"{mode}_voice.mp3"), cfg["min_sec"])
    duration = round(min(cfg["max_sec"], max(cfg["min_sec"], probe_audio_duration(voice_path, cfg["min_sec"]))), 2)
    orientation = "landscape" if cfg["width"] > cfg["height"] else "portrait"
    bg_path = fetch_bg_media_with_callback("islamic mosque night", str(temp_dir / f"{mode}_bg.mp4"), orientation)
    out_mp4 = str(temp_dir / f"{mode}_final_output.mp4")
    ok = render_with_callback(bg_path, voice_path, out_mp4, cfg, duration)
    return {"status": "ok" if ok else "error", "mode": mode, "output": out_mp4 if ok else None, "duration": duration}

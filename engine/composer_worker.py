from pathlib import Path
from config.paths import TEMP_DIR, ensure_runtime_dirs, track_used
from engine.status import LiveStatusTracker
from engine.audio_utils_worker import get_audio_duration
from engine.clip_cutter_worker import verify_bg_clip
from engine.music_mixer_worker import prepare_music_track
from engine.voice_mixer_worker import prepare_voice_track
from engine.ffmpeg_render_worker import render_final_mp4
from error_monitor.health_check_worker import check_ffmpeg
from font_downloader_worker import download_all_fonts
from arabic.arabic_translator import to_arabic
from english.english_translator import to_english
from hindi.hindi_translator import to_hindi
from hindi.hindi_tts_config import HINDI_TTS_VOICE
from intro_3_to_5sec.intro_ai_worker import get_intro_config
from intro_3_to_5sec.intro_maker_worker import create_intro_png
from cta_3_to_5sec.cta_ai_worker import get_cta_config
from cta_3_to_5sec.cta_maker_worker import create_cta_png
from outro_3_to_5sec.outro_ai_worker import get_outro_config
from outro_3_to_5sec.outro_maker_worker import create_outro_png
from video_main.caption_worker import align_languages
from video_main.composer_image_worker import render_caption_frame
from islamic_data.get_hadith_fetching import get_daily_hadith
from islamic_data.hijri_date_fetching import get_hijri_date
from tts_voice.edge_tts_fetching import synth_edge_tts
from tts_voice.elevenlabs_fetching import synth_elevenlabs
from stock_media.pexels_video_fetching import fetch_pexels
from stock_media.pixabay_video_fetching import fetch_pixabay_vid
from stock_media.coverr_fetching import fetch_coverr
from stock_media.pixabay_music_fetching import fetch_music

def build_bilingual_video(mode: str, cfg: dict, live_send: bool = True) -> dict:
    ensure_runtime_dirs()
    check_ffmpeg()
    download_all_fonts()
    track_used("engine/composer_worker.py")
    tracker = LiveStatusTracker(mode=mode, enabled=live_send)
    tracker.update("Init", True, "Intro + 3-Lang Main + AI Hindi Voice + CTA + Outro", force=True)

    intro_cfg = get_intro_config()
    cta_cfg = get_cta_config()
    outro_cfg = get_outro_config()
    hijri_str = (get_hijri_date() or {}).get("hijri", "")
    hadith = get_daily_hadith()

    en_text = to_english(hadith.get("english", "The reward of deeds depends upon the intentions."))
    ar_text = hadith.get("arabic") or to_arabic(en_text)
    hi_text = to_hindi(en_text)

    aligned = align_languages(ar_text, en_text, hi_text=hi_text, lang_mode="trilingual")

    speech_hi = "। ".join(x["hi"] for x in aligned if x.get("hi")) or hi_text
    voice_path = str(TEMP_DIR / f"{mode}_voice.mp3")
    voice_file = prepare_voice_track(
        synth_edge_tts(speech_hi, voice_path, voice=HINDI_TTS_VOICE) or synth_elevenlabs(speech_hi, voice_path)
    )

    intro_dur = intro_cfg["duration_sec"] if intro_cfg["enabled"] else 0.0
    cta_dur = cta_cfg["duration_sec"] if cta_cfg["enabled"] else 0.0
    outro_dur = outro_cfg["duration_sec"] if outro_cfg["enabled"] else 0.0
    voice_dur = get_audio_duration(voice_file, fallback=float(cfg["min_sec"]))
    duration = round(min(float(cfg["max_sec"]), max(float(cfg["min_sec"]), intro_dur + voice_dur + cta_dur + outro_dur + 1.0)), 2)

    music_file = prepare_music_track(fetch_music(duration, str(TEMP_DIR / f"{mode}_music.mp3")))
    orientation = "landscape" if cfg["width"] > cfg["height"] else "portrait"
    bg_path = str(TEMP_DIR / f"{mode}_bg.mp4")
    bg_file = verify_bg_clip(
        fetch_pexels("mosque night architecture", bg_path, orientation)
        or fetch_pixabay_vid("night sky stars", bg_path, orientation)
        or fetch_coverr("nature night", bg_path)
    )

    overlays = []
    if intro_cfg["enabled"] and intro_dur > 0:
        intro_png = str(TEMP_DIR / f"{mode}_intro.png")
        create_intro_png(intro_png, cfg["width"], cfg["height"], hadith=hadith, hijri_str=hijri_str)
        overlays.append((intro_png, 0.0, round(intro_dur, 3)))

    main_start = round(intro_dur, 3)
    main_end = round(max(main_start + 1.5, duration - cta_dur - outro_dur), 3)
    step = (main_end - main_start) / max(1, len(aligned))
    for idx, row in enumerate(aligned):
        png = TEMP_DIR / f"{mode}_chunk_{idx:03d}.png"
        render_caption_frame(png, cfg["width"], cfg["height"], row, idx, lang_mode="trilingual")
        overlays.append((str(png), round(main_start + idx * step, 3), round(main_start + (idx + 1) * step, 3)))

    cta_end = main_end
    if cta_cfg["enabled"] and cta_dur > 0:
        cta_png = str(TEMP_DIR / f"{mode}_cta.png")
        create_cta_png(cta_png, cfg["width"], cfg["height"])
        cta_end = round(min(duration - outro_dur, main_end + cta_dur), 3)
        overlays.append((cta_png, main_end, cta_end))

    if outro_cfg["enabled"] and outro_dur > 0:
        outro_png = str(TEMP_DIR / f"{mode}_outro.png")
        create_outro_png(outro_png, cfg["width"], cfg["height"])
        overlays.append((outro_png, cta_end, round(duration, 3)))

    out_mp4 = str(TEMP_DIR / f"{mode}_final_output.mp4")
    ok = render_final_mp4(bg_file, overlays, voice_file, music_file, out_mp4, cfg["width"], cfg["height"], cfg["fps"], duration, cfg["crf"])
    tracker.update("Render", ok, Path(out_mp4).name if ok else "Failed", force=True)
    return {"status": "ok" if ok else "error", "mode": mode, "output": out_mp4 if ok else None}

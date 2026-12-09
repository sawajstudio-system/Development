from config9.paths3 import TEMP_DIR, track_used
from engine12.history_worker6 import load_used_ids, save_used_id
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from tts_voice25.tts_base4 import synthesize_hindi_voice
from engine12.audio_utils_worker2 import get_audio_duration
from stock_media23.pexels_video_fetching5 import fetch_background_media
from video_main26.composer_image_worker4 import render_three_lang_overlay
from intro_3_to_5sec17.intro_maker_worker4 import build_dynamic_intro_card
from outro_3_to_5sec21.outro_maker_worker5 import build_dynamic_outro_card
from cta_3_to_5sec10.cta_maker_worker4 import build_dynamic_cta_card
from engine12.ffmpeg_render_worker5 import render_complete_video
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

def run_video_pipeline(mode: str = "story", target_sec: int = 50, live_send: bool = True) -> dict:
    track_used("engine12/pipeline_worker9.py")
    used_ids = load_used_ids()
    content = fetch_daily_islamic_content(used_ids)
    script = generate_script_bundle(content, mode=mode)

    voice_path = str(TEMP_DIR / f"{mode}_voice.mp3")
    synthesize_hindi_voice(script["hindi_narration"], voice_path)
    duration = get_audio_duration(voice_path)

    bg_media = fetch_background_media(mode)
    overlays = [
        render_three_lang_overlay(mode, idx, seg)
        for idx, seg in enumerate(script.get("segments", []))
    ]

    intro_png = build_dynamic_intro_card(mode, script, content.get("hijri", ""))
    outro_png = build_dynamic_outro_card(mode, script)
    cta_png = build_dynamic_cta_card(mode, script)

    final_video = render_complete_video(
        prefix=mode,
        bg_media=bg_media,
        overlays=overlays,
        voice_mp3=voice_path,
        duration=duration,
        intro_png=intro_png,
        outro_png=outro_png,
        cta_png=cta_png,
    )

    save_used_id(content.get("id", ""))
    gdrive_id = upload_to_gdrive(final_video, mode)

    return {
        "status": "success",
        "mode": mode,
        "output": final_video,
        "provider": script.get("provider"),
        "gdrive_file_id": gdrive_id,
    }

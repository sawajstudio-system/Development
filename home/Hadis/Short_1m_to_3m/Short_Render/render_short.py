from home.Common import ffmpeg_renderer, voiceover_helper
from home.Hadis.Long_3m_to_10m.Long_Render import background_video, trilingual_overlay, word_swapper
from home.Hadis.Short_1m_to_3m.Fetching import hadis_short_fetch

def prepare_short_render_plan(collection="bukhari", hadis_number=1, query="peaceful islamic architecture"):
    hadis = hadis_short_fetch.fetch_short_hadis(collection=collection, hadis_number=hadis_number)
    overlay = trilingual_overlay.build_overlay_payload(arabic=hadis.get("arabic", ""), hindi=hadis.get("hindi", ""), english=hadis.get("english", ""), reference=f"{collection.title()} #{hadis_number} (Short)")
    segments = word_swapper.build_segments(hadis.get("hindi") or hadis.get("english") or "", words_per_segment=4)
    video = background_video.pick_background_video(query=query)
    return {"format": "short_1m_to_3m", "hadis": hadis, "overlay": overlay, "segments": segments, "background_video": video}

def render_short_mp4(collection="bukhari", hadis_number=1, query="peaceful islamic architecture", output_mp4="output/short_hadis.mp4", duration=90, voiceover=True):
    plan = prepare_short_render_plan(collection=collection, hadis_number=hadis_number, query=query)
    bg_url = (plan.get("background_video") or {}).get("url")
    if not bg_url:
        raise RuntimeError("Background video URL missing for short render.")
    bg_path = ffmpeg_renderer.download_media(bg_url, "tmp/bg_short.mp4")
    narration_src = plan["hadis"].get("hindi") or plan["hadis"].get("english") or ""
    audio_path = voiceover_helper.synthesize_narration(narration_src, "tmp/voice_short.mp3") if voiceover else None
    return ffmpeg_renderer.render_mp4(bg_video_path=bg_path, output_mp4=output_mp4, title_text=plan["overlay"]["reference"], body_text=narration_src, duration=duration, width=1080, height=1920, audio_path=audio_path)

def run(*args, **kwargs):
    if kwargs.get("render"):
        return render_short_mp4(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1), query=kwargs.get("query", "peaceful islamic architecture"), output_mp4=kwargs.get("output_mp4", "output/short_hadis.mp4"), duration=kwargs.get("duration", 90), voiceover=kwargs.get("voiceover", True))
    return prepare_short_render_plan(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1), query=kwargs.get("query", "peaceful islamic architecture"))

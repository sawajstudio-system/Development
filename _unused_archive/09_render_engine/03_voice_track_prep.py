from 09_render_engine.02_clip_verifier import verify_media_file


def prepare_voice_track(voice_path: str | None) -> str | None:
    return verify_media_file(voice_path)

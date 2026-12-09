from 09_render_engine.02_clip_verifier import verify_media_file


def prepare_music_track(music_path: str | None) -> str | None:
    return verify_media_file(music_path)

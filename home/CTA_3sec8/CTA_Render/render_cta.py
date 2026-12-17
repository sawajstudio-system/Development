from home.CTA import cta_builder
from home.Common import ffmpeg_renderer

def build_cta_plan(message="Subscribe for daily trilingual Hadis", duration=8):
    scene = cta_builder.build_cta(message=message)
    scene["duration"] = max(1, int(duration))
    return scene

def render_cta_mp4(bg_video_path, output_mp4="output/cta.mp4", message="Subscribe for daily trilingual Hadis", duration=8, width=1080, height=1920):
    plan = build_cta_plan(message=message, duration=duration)
    return ffmpeg_renderer.render_mp4(bg_video_path=bg_video_path, output_mp4=output_mp4, title_text="Join Sawajstudio", body_text=plan["message"], duration=plan["duration"], width=width, height=height, lang="english")

def run(*args, **kwargs):
    if kwargs.get("render") and kwargs.get("bg_video_path"):
        return render_cta_mp4(bg_video_path=kwargs["bg_video_path"], output_mp4=kwargs.get("output_mp4", "output/cta.mp4"), message=kwargs.get("message", "Subscribe for daily trilingual Hadis"), duration=kwargs.get("duration", 8), width=kwargs.get("width", 1080), height=kwargs.get("height", 1920))
    return build_cta_plan(message=kwargs.get("message", "Subscribe for daily trilingual Hadis"), duration=kwargs.get("duration", 8))

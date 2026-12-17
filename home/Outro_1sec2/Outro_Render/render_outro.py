from home.Common import ffmpeg_renderer
from home.Outro import outro_builder

def build_outro_plan(closing_text="JazakAllah Khair for watching", duration=2):
    scene = outro_builder.build_outro(closing_text=closing_text)
    scene["duration"] = max(1, int(duration))
    return scene

def render_outro_mp4(bg_video_path, output_mp4="output/outro.mp4", closing_text="JazakAllah Khair for watching", duration=2, width=1080, height=1920):
    plan = build_outro_plan(closing_text=closing_text, duration=duration)
    return ffmpeg_renderer.render_mp4(bg_video_path=bg_video_path, output_mp4=output_mp4, title_text="Sawajstudio Hadis", body_text=plan["closing_text"], duration=plan["duration"], width=width, height=height, lang="english")

def run(*args, **kwargs):
    if kwargs.get("render") and kwargs.get("bg_video_path"):
        return render_outro_mp4(bg_video_path=kwargs["bg_video_path"], output_mp4=kwargs.get("output_mp4", "output/outro.mp4"), closing_text=kwargs.get("closing_text", "JazakAllah Khair for watching"), duration=kwargs.get("duration", 2), width=kwargs.get("width", 1080), height=kwargs.get("height", 1920))
    return build_outro_plan(closing_text=kwargs.get("closing_text", "JazakAllah Khair for watching"), duration=kwargs.get("duration", 2))

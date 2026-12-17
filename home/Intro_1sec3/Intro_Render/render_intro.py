from home.Common import ffmpeg_renderer
from home.Intro import intro_builder

def build_intro_plan(title="Sawajstudio Hadis", subtitle="Arabic • Hindi • English", duration=3):
    scene = intro_builder.build_intro(title=title, subtitle=subtitle)
    scene["duration"] = max(1, int(duration))
    return scene

def render_intro_mp4(bg_video_path, output_mp4="output/intro.mp4", title="Sawajstudio Hadis", subtitle="Arabic • Hindi • English", duration=3, width=1080, height=1920):
    plan = build_intro_plan(title=title, subtitle=subtitle, duration=duration)
    return ffmpeg_renderer.render_mp4(bg_video_path=bg_video_path, output_mp4=output_mp4, title_text=plan["title"], body_text=plan["subtitle"], duration=plan["duration"], width=width, height=height, lang="english")

def run(*args, **kwargs):
    if kwargs.get("render") and kwargs.get("bg_video_path"):
        return render_intro_mp4(bg_video_path=kwargs["bg_video_path"], output_mp4=kwargs.get("output_mp4", "output/intro.mp4"), title=kwargs.get("title", "Sawajstudio Hadis"), subtitle=kwargs.get("subtitle", "Arabic • Hindi • English"), duration=kwargs.get("duration", 3), width=kwargs.get("width", 1080), height=kwargs.get("height", 1920))
    return build_intro_plan(title=kwargs.get("title", "Sawajstudio Hadis"), subtitle=kwargs.get("subtitle", "Arabic • Hindi • English"), duration=kwargs.get("duration", 3))

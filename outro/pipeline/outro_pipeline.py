from pathlib import Path
from core.config import load_config
from core.script_gen import build_run_brief, generate_outro_script
from core.tts import synthesize_voice
from core.video_build import build_outro_video
from core.upload import upload_outro
from core.notify import send_telegram


def run_outro(topic: str = "Sawaj Studio") -> str:
    brief = build_run_brief()
    cfg = load_config()
    out_dir = Path(cfg.get("project", {}).get("output_dir", "outro/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*"):
        if old.name != ".gitkeep" and old.is_file():
            old.unlink()
    script = generate_outro_script(brief)
    audio = synthesize_voice(script, out_dir / "sawaj_studio_outro_voice.mp3")
    video = build_outro_video(audio, out_dir / "sawaj_studio_outro.mp4", headline=brief["headline"], query=brief["query"])
    status = upload_outro(video)
    if cfg.get("notify", {}).get("telegram", True):
        send_telegram(
            f"[Sawaj Studio OUTRO 1s-2s] {brief['headline']} | {status} | {script[:120]}",
            video_path=video if cfg.get("notify", {}).get("send_video", True) else None,
        )
    return status

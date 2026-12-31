import subprocess, time
from pathlib import Path
import config
from modules.audio_generator import generate_audio
from modules.cta import build_cta
from modules.hadees_fetching import fetch_hadees
from modules.intro import build_intro
from modules.outro import build_outro
from modules.video_fetching import fetch_background_video

def render_hadees_pipeline(kind: str, width: int, height: int,
                           count: int = 1, include_cta: bool = True) -> Path:
    run_id = int(time.time())
    work = config.TMP_OUT_DIR / "_work" / f"{kind}_{run_id}"
    out_dir = config.TMP_OUT_DIR / kind
    work.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    clips = [Path(build_intro(str(work / "01_intro.mp4"), width, height, 3))]
    for idx, q in enumerate(fetch_hadees(count=count, lang=config.VIDEO_LANG), 1):
        bg = fetch_background_video("bg", str(work / f"bg_{idx}.mp4"), width, height, 6)
        vo = generate_audio(f"{q['text']} — {q['source']}", str(work / f"vo_{idx}.mp3"))
        seg = work / f"seg_{idx}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-i", bg, "-i", vo, "-shortest",
             "-c:v", "libx264", "-preset", "veryfast",
             "-c:a", "aac", "-pix_fmt", "yuv420p", str(seg)],
            check=True,
        )
        clips.append(seg)
    if include_cta:
        clips.append(Path(build_cta(str(work / "03_cta.mp4"), width, height, 3)))
    clips.append(Path(build_outro(str(work / "04_outro.mp4"), width, height, 3)))

    lst = work / "concat.txt"
    lst.write_text("\n".join(f"file '{c.resolve()}'" for c in clips) + "\n", encoding="utf-8")
    final_mp4 = out_dir / f"Sawajstudio_{kind}_{run_id}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
         "-c:a", "aac", "-movflags", "+faststart", str(final_mp4)],
        check=True,
    )
    return final_mp4

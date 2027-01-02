import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.assemble import assemble_short_video
from core.upload import upload_short
from core.notify import send_telegram

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--topic", default="Sawaj Studio")
    p.parse_args()
    out_dir = Path("short/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4 = assemble_short_video(out_dir, bgm_vol=0.14)
    if not mp4.exists() or mp4.stat().st_size < 10000:
        raise RuntimeError(f"Missing output: {mp4}")
    status = upload_short(mp4)
    send_telegram(f"[Sawaj Studio SHORT] {status}", mp4)
    print(status)

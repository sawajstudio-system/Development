import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.build_part import build_part_clip
from core.upload import upload_part
from core.notify import send_telegram

if __name__ == "__main__":
    mp4 = Path("engage/output/sawaj_studio_engage.mp4")
    build_part_clip(mp4, 4.0)
    if not mp4.exists() or mp4.stat().st_size < 5000:
        raise RuntimeError("Generated mp4 missing or empty")
    status = upload_part(mp4)
    send_telegram(f"[Sawaj Studio ENGAGE] {status}", mp4)
    print(status)

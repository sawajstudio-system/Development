import os
from pathlib import Path
import requests


def send_telegram(message: str, video_path: Path | None = None) -> None:
    token = os.getenv("TELEGRAM_API_REPORT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_API_REPORT_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("TELEGRAM_SKIPPED: missing credentials")
        return
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": message}, timeout=30)
    print(f"TELEGRAM_MSG_STATUS={r.status_code}")
    r.raise_for_status()
    if video_path and video_path.exists() and video_path.stat().st_size > 1000:
        size_mb = video_path.stat().st_size / (1024 * 1024)
        if size_mb <= 48.0:
            with video_path.open("rb") as f:
                vr = requests.post(
                    f"https://api.telegram.org/bot{token}/sendVideo",
                    data={"chat_id": chat_id, "caption": message[:900]},
                    files={"video": (video_path.name, f, "video/mp4")},
                    timeout=300,
                )
            print(f"TELEGRAM_VIDEO_STATUS={vr.status_code}")
            vr.raise_for_status()
        else:
            print(f"TELEGRAM_VIDEO_SKIPPED size={size_mb:.1f}MB (use GDrive link)")

import os
from pathlib import Path
import requests


def send_telegram(message: str, video_path: Path | None = None) -> None:
    token = os.getenv("TELEGRAM_API_REPORT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_API_REPORT_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message},
        timeout=30,
    ).raise_for_status()
    if video_path and video_path.exists() and video_path.stat().st_size > 1000:
        with video_path.open("rb") as f:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendVideo",
                data={"chat_id": chat_id, "caption": message[:900]},
                files={"video": (video_path.name, f, "video/mp4")},
                timeout=180,
            ).raise_for_status()

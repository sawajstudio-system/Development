import os
from pathlib import Path
import requests

def send_telegram(message: str, video_path: Path | None = None) -> None:
    token, chat = os.getenv("TELEGRAM_API_REPORT_TOKEN", "").strip(), os.getenv("TELEGRAM_API_REPORT_CHAT_ID", "").strip()
    if token and chat:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat, "text": message}, timeout=30)
        if video_path and video_path.exists():
            with video_path.open("rb") as f:
                requests.post(f"https://api.telegram.org/bot{token}/sendVideo", data={"chat_id": chat, "caption": message[:900]}, files={"video": (video_path.name, f, "video/mp4")}, timeout=180)

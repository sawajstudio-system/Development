import json, os, urllib.request
from config.paths import track_used

class LiveStatusTracker:
    def __init__(self, mode: str, enabled: bool = True):
        track_used("engine/status.py")
        self.mode = mode
        self.enabled = enabled
        self.token = (os.getenv("TELEGRAM_API_REPORT_TOKEN") or "").strip()
        self.chat_id = (os.getenv("TELEGRAM_API_REPORT_CHAT_ID") or "").strip()

    def update(self, step: str, ok: bool, info: str = "", force: bool = False):
        if not (self.enabled and self.token and self.chat_id and force):
            return
        try:
            req = urllib.request.Request(
                f"https://api.telegram.org/bot{self.token}/sendMessage",
                data=json.dumps({"chat_id": self.chat_id, "text": f"📡 [{self.mode.upper()}] {step}: {info}"}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=15)
        except Exception:
            pass

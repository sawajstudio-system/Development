import json, os, urllib.request

def send_message(text: str, chat_id: str | None = None, token: str | None = None) -> dict:
    bot_token = (token or os.getenv("TELEGRAM_API_REPORT_TOKEN") or os.getenv("TELEGRAM_TOKEN") or "").strip()
    target_chat = (chat_id or os.getenv("TELEGRAM_API_REPORT_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID") or "").strip()
    if not bot_token or not target_chat:
        raise RuntimeError("Telegram token or chat_id not set")
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    body = json.dumps({"chat_id": target_chat, "text": str(text or "").strip()}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return send_message(text=text, chat_id=kwargs.get("chat_id"), token=kwargs.get("token"))

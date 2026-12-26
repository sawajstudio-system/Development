import os, requests
def send_telegram_message(text):
    tok=os.environ.get("TELEGRAM_API_REPORT_TOKEN",""); chat=os.environ.get("TELEGRAM_API_REPORT_CHAT_ID","")
    if not (tok and chat): return False
    try:
        requests.post("https://api.telegram.org/bot"+tok+"/sendMessage", json={"chat_id":chat,"text":text}, timeout=20); return True
    except Exception: return False

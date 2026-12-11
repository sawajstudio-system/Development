import os
import requests
from config9.paths3 import TEMP_DIR, track_used
from engine12.history_worker6 import load_used_ids, save_used_id
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.step2_script import get_script
from ai_text6.social_caption_worker11 import generate_social_caption
from tts_voice25.step3_audio import generate_audio
from stock_media23.step4_video import get_videos
from engine12.step5_subtitle import create_ass
from engine12.step6_render import render_video
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

def send_tg(msg: str) -> None:
    token = (os.getenv("TELEGRAM_TOKEN") or "").strip()
    chat_id = (os.getenv("TELEGRAM_CHAT_ID") or "").strip()
    if not token or not chat_id:
        raise RuntimeError("Telegram credentials missing; halting workflow.")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(url, json={"chat_id": chat_id, "text": msg, "parse_mode": "HTML"}, timeout=15)
    if resp.status_code != 200:
        raise RuntimeError(f"Telegram send failed ({resp.status_code}): {resp.text}")

def run(mode: str = "story") -> None:
    track_used("engine12/orchestrator.py")
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    send_tg(f"🤖 <b>Sawaj Hadith Bot Started</b> | Mode: <b>{mode}</b>")

    try:
        used_ids = load_used_ids()
        content = fetch_daily_islamic_content(used_ids)
        if content.get("id"):
            save_used_id(content["id"])
        send_tg(f"✅ <b>1/6 New Authentic Content:</b> {content.get('reference', 'Islamic Source')} (<code>{content.get('id')}</code>)")

        script = get_script(content, mode)
        caption = generate_social_caption(content, mode)
        send_tg("✅ <b>2/6 Script + Social Media Caption Ready</b>")

        voice_path, total_dur, timings = generate_audio(script.get("segments", []), script.get("hindi_narration", ""))
        send_tg(f"✅ <b>3/6 100% Hindi Audio Sync Ready</b> ({int(total_dur)}s)")

        vids = get_videos(mode)
        send_tg(f"✅ <b>4/6 Background Clips Ready</b> ({len(vids)} clips)")

        ass_path = create_ass(script.get("segments", []), timings)
        send_tg("✅ <b>5/6 Typing Subtitles Ready</b>")

        final_vid = render_video(vids, voice_path, ass_path, total_dur, mode)
        send_tg("✅ <b>6/6 Video Rendered (Intro, Outro & CTA Ready)</b>")

        drive_id = upload_to_gdrive(final_vid, mode)
        if drive_id:
            drive_link = f"https://drive.google.com/file/d/{drive_id}/view"
            send_tg(f"🎉 <b>Video Ready & Uploaded!</b>\n<a href='{drive_link}'>Watch Video on Google Drive</a>\n\n📱 <b>Social Caption:</b>\n{caption}")
        else:
            send_tg(f"⚠️ <b>Video Rendered</b> (GDrive skipped/missing)\n\n📱 <b>Social Caption:</b>\n{caption}")
    except Exception as exc:
        send_tg(f"❌ <b>Bot Error:</b> {str(exc)}")
        raise

if __name__ == "__main__":
    run((os.getenv("VIDEO_MODE") or "story").strip().lower())

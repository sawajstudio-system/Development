import os, subprocess, requests
from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.step2_script import get_script
from tts_voice25.step3_audio import generate_audio
from stock_media23.step4_video import get_videos
from engine12.step5_subtitle import create_ass
from engine12.step6_render import render_video
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive
def send_tg(msg):
    token, chat_id = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id: return
    try: requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": msg, "parse_mode": "HTML"}, timeout=15)
    except: pass
def run(mode="story"):
    send_tg(f"🚀 <b>Video Generation Started ({mode})</b>")
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    try:
        content = fetch_daily_islamic_content(set())
        send_tg(f"✅ 1/6 Content Fetched: <b>{content.get('reference')}</b>")
        script = get_script(content, mode)
        send_tg("✅ 2/6 AI Script & Segments Generated.")
        voice, dur, timings = generate_audio(script.get("segments", []), script.get("hindi_narration", ""))
        send_tg(f"✅ 3/6 Audio Generated ({int(dur)}s).")
        vids = get_videos(mode)
        send_tg("✅ 4/6 Background Videos Downloaded.")
        ass = create_ass(script.get("segments", []), timings)
        send_tg("✅ 5/6 Subtitles Created.")
        final_vid = render_video(vids, voice, ass, dur, mode)
        send_tg("✅ 6/6 Video Rendered.")
        drive_id = upload_to_gdrive(final_vid, mode)
        if drive_id: send_tg(f"🎉 <b>SUCCESS!</b>\n<a href='https://drive.google.com/file/d/{drive_id}/view'>Watch Video</a>")
        else: send_tg("⚠️ Video Rendered, GDrive Upload Failed.")
    except Exception as e: send_tg(f"❌ <b>Error:</b> {str(e)}")
if __name__ == "__main__": run(os.getenv("VIDEO_MODE", "story"))

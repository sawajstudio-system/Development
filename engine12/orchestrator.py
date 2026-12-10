import os, subprocess
from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.step2_script import get_script
from tts_voice25.step3_audio import generate_audio
from stock_media23.step4_video import get_videos
from engine12.step5_subtitle import create_ass
from engine12.step6_render import render_video
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

# --- CURL BASED TELEGRAM SENDER (Exactly like working txt/zip file) ---
def send_tg(msg):
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("❌ Telegram secrets missing in environment!")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    cmd = [
        "curl", "-fsS", "--max-time", "30", "-X", "POST", url,
        "--data-urlencode", f"chat_id={chat_id}",
        "--data-urlencode", f"text={msg}",
        "--data-urlencode", "parse_mode=HTML"
    ]
    print(f"Sending Telegram: {msg[:50]}...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode == 0:
        print("✅ Telegram Sent Successfully")
    else:
        print(f"❌ Telegram Error: {res.stderr}")

def run(mode="story"):
    send_tg(f"🚀 <b>Video Generation Started ({mode})</b>")
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    try:
        content = fetch_daily_islamic_content(set())
        send_tg("✅ 1/6 Content Fetched.")
        script = get_script(content, mode)
        send_tg("✅ 2/6 AI Script Generated.")
        voice, dur, timings = generate_audio(script.get("segments", []))
        send_tg("✅ 3/6 Hindi Audio Generated.")
        vids = get_videos(mode)
        send_tg("✅ 4/6 Stock Videos Downloaded.")
        ass = create_ass(script.get("segments", []), timings)
        send_tg("✅ 5/6 Subtitles Created.")
        final_vid = render_video(vids, voice, ass, dur, mode)
        send_tg("✅ 6/6 Video Rendered.")
        drive_id = upload_to_gdrive(final_vid, mode)
        if drive_id:
            send_tg(f"🎉 <b>SUCCESS!</b>\n<a href='https://drive.google.com/file/d/{drive_id}/view'>Click Here to Watch Video</a>")
        else:
            send_tg("⚠️ Video Rendered, but GDrive Upload failed.")
    except Exception as e:
        send_tg(f"❌ <b>Error Occurred:</b> {str(e)}")
        print(e)

if __name__ == "__main__":
    run(os.getenv("VIDEO_MODE", "story"))

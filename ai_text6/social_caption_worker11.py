import os
import re
import requests
from config9.paths3 import TEMP_DIR, track_used

def generate_social_caption(content: dict, mode: str = "story") -> str:
    track_used("ai_text6/social_caption_worker11.py")
    ref = (content or {}).get("reference", "Authentic Hadith")
    en_txt = (content or {}).get("english", "")
    ar_txt = (content or {}).get("arabic", "")

    default_tags = "#Hadith #Quran #IslamicReminders #SawajStudio #DailyHadith #HindiIslam #IslamicShorts"
    prompt = (
        f"Create a clean, engaging social media caption in Hindi + English for a {mode} video about:\n"
        f"Reference: {ref}\n"
        f"English: {en_txt}\n"
        f"Arabic: {ar_txt}\n"
        "Include 2-3 short lines and 6-8 relevant hashtags at the end. Keep it respectful and concise."
    )

    for env_name, url, model in [
        ("GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile"),
        ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions", "google/gemini-2.0-flash-001"),
    ]:
        key = (os.getenv(env_name) or "").strip()
        if not key:
            continue
        try:
            r = requests.post(
                url,
                headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                timeout=25,
            )
            if r.status_code == 200:
                txt = (r.json().get("choices") or [{}])[0].get("message", {}).get("content", "").strip()
                if txt:
                    TEMP_DIR.mkdir(parents=True, exist_ok=True)
                    (TEMP_DIR / "social_caption.txt").write_text(txt, encoding="utf-8")
                    return txt
        except Exception:
            pass

    clean_en = re.sub(r"\s+", " ", en_txt).strip()
    caption = f"📖 {ref}\n\n✨ {clean_en}\n\nसही हदीस और क़ुरआन की रोशनी में हर दिन एक नया सबक़।\n\n{default_tags}"
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    (TEMP_DIR / "social_caption.txt").write_text(caption, encoding="utf-8")
    return caption

import json, re, os, requests, time
def get_script(content, mode="story"):
    ar_src = content.get("arabic", "")
    en_src = content.get("english", "")
    ref = content.get("reference", "")
    
    prompt = f"""
    Here is the ORIGINAL Islamic text: {en_src}
    Your task: Write a full, complete Hindi narration explaining this text in 50-80 words. 
    Also, break this explanation into 10-15 short segments for a video.
    Each segment MUST have exactly 2 words in Arabic, 2 words in Hindi, and 2 words in English.
    
    Return ONLY valid JSON:
    {{
      "hindi_narration": "Full Hindi explanation here",
      "segments": [
        {{"ar": "2 words", "hi": "2 words", "en": "2 words"}},
        ...
      ]
    }}
    """
    
    keys = [
        ("Gemini", os.getenv("GEMINI_API_KEY"), "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + str(os.getenv("GEMINI_API_KEY"))),
        ("Groq", os.getenv("GROQ_API_KEY"), "https://api.groq.com/openai/v1/chat/completions"),
        ("OpenRouter", os.getenv("OPENROUTER_API_KEY"), "https://openrouter.ai/api/v1/chat/completions")
    ]
    for name, key, url in keys:
        if not key: continue
        try:
            if name == "Gemini": res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            elif name == "Groq": res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "OpenRouter": res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            if res.status_code == 200:
                match = re.search(r"\{[\s\S]*\}", res.text)
                if match:
                    parsed = json.loads(match.group(0))
                    if parsed and parsed.get("segments") and parsed.get("hindi_narration"):
                        return parsed
        except Exception: time.sleep(2)
    
    return {
        "hindi_narration": f"इस हदीस में बताया गया है: {en_src}. हमें इस पर अमल करना चाहिए और अल्लाह से नेकी की दुआ करनी चाहिए। यह हदीस हमें सिखाती है कि हमारे सभी काम सही नीयत से होने चाहिए।",
        "segments": [
            {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
            {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
            {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"},
            {"ar": "اللَّهِ صَلَّى", "hi": "अल्लाह ने", "en": "Allah sent"},
            {"ar": "اللَّهُ عَلَيْهِ", "hi": "उन पर", "en": "upon him"},
            {"ar": "وَسَلَّمَ", "hi": "रहमत हो", "en": "mercy be"},
            {"ar": "كُلُّ امْرِئٍ", "hi": "हर इंसान", "en": "Every person"},
            {"ar": "مَا نَوَى", "hi": "जो चाहे", "en": "what intends"}
        ]
    }

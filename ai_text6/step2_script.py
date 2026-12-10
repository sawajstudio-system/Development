import json, re, os, requests, time
def get_script(content, mode="story"):
    ar_src = content.get("arabic", "")
    en_src = content.get("english", "")
    ref = content.get("reference", "")
    
    prompt = f"""
    Here is the ORIGINAL Islamic text (Hadith/Quran):
    Arabic: {ar_src}
    English: {en_src}
    Reference: {ref}

    Your task:
    1. Write a natural, warm Hindi narration (50-70 words) explaining the meaning of this EXACT text. Do not invent a new Hadith.
    2. Create 10-15 short segments for the video based on this text. Each segment MUST have exactly 2 words for Arabic, 2 words in Hindi, and 2 words in English.
    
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
            if name == "Gemini":
                res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            elif name == "Groq":
                res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "OpenRouter":
                res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            
            if res.status_code == 200:
                raw = res.text
                match = re.search(r"\{[\s\S]*\}", raw)
                if match:
                    parsed = json.loads(match.group(0))
                    if parsed and parsed.get("segments") and parsed.get("hindi_narration"):
                        return parsed
        except Exception as e: 
            print(f"{name} failed: {e}")
            time.sleep(2)
    
    # Fallback if AI fails (Still safe)
    return {
        "hindi_narration": f"इस हदीस में बताया गया है: {en_src}. हमें इस पर अमल करना चाहिए और अल्लाह से नेकी की दुआ करनी चाहिए।",
        "segments": [
            {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
            {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
            {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"},
            {"ar": "اللَّهِ صَلَّى", "hi": "अल्लाह ने", "en": "Allah sent"},
            {"ar": "اللَّهُ عَلَيْهِ", "hi": "उन पर", "en": "upon him"},
            {"ar": "وَسَلَّمَ", "hi": "रहमत हो", "en": "mercy be"}
        ]
    }

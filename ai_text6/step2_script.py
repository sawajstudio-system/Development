import json, re, os, requests, time
def get_script(content, mode="story"):
    ar_src = content.get("arabic", "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ")
    en_src = content.get("english", "Actions are judged by intentions.")
    seg_count = 3 if mode == "story" else (5 if mode == "short" else 8)
    
    prompt = f"""
    You are an Islamic content writer. Based on this Hadith: {en_src}
    Create {seg_count} short segments for a video.
    Return ONLY JSON format:
    {{"segments": [{{"ar": "2 words", "hi": "2 words", "en": "2 words"}}]}}
    Ensure each segment has EXACTLY 2 words for each language.
    """
    
    keys = [
        ("Gemini", os.getenv("GEMINI_API_KEY"), "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + str(os.getenv("GEMINI_API_KEY"))),
        ("Groq", os.getenv("GROQ_API_KEY"), "https://api.groq.com/openai/v1/chat/completions"),
        ("OpenRouter", os.getenv("OPENROUTER_API_KEY"), "https://openrouter.ai/api/v1/chat/completions"),
        ("Nvidia", os.getenv("NVIDIA_API_KEY"), "https://integrate.api.nvidia.com/v1/chat/completions")
    ]
    for name, key, url in keys:
        if not key: continue
        for attempt in range(3):
            try:
                print(f"Trying AI: {name} (Attempt {attempt+1})")
                if name == "Gemini":
                    res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
                elif name == "Groq":
                    res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
                elif name == "OpenRouter":
                    res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
                elif name == "Nvidia":
                    res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "meta/llama-3.1-70b-instruct", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
                
                if res.status_code == 200:
                    raw = res.text
                    match = re.search(r"\{[\s\S]*\}", raw)
                    if match:
                        parsed = json.loads(match.group(0))
                        if parsed and parsed.get("segments"):
                            print(f"✅ AI Success: {name}")
                            return parsed # RETURNS REAL AI DATA
            except Exception as e: 
                print(f"{name} failed: {e}")
                time.sleep(2)
    
    print("⚠️ All AI failed. Using fallback script.")
    return {"segments": [
        {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
        {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
        {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"}
    ]}

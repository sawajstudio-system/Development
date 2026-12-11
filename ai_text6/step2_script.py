import json, re, os, requests, time
def get_script(content, mode="story"):
    ar_src = content.get("arabic", "")
    en_src = content.get("english", "")
    prompt = f"""
    Here is the ORIGINAL Islamic text: {en_src}
    Your task: Create a Hindi explanation and break it into 10-15 short segments.
    Each segment MUST have:
    - "hi_speak": The exact Hindi words spoken in this segment (2-3 words ONLY).
    - "ar_display": 2 words in Arabic.
    - "hi_display": 2 words in Hindi.
    - "en_display": 2 words in English.
    Return ONLY valid JSON: {{"segments": [{{"hi_speak": "...", "ar_display": "...", "hi_display": "...", "en_display": "..."}}]}}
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
                    if parsed and parsed.get("segments"): return parsed
        except Exception: time.sleep(2)
    return {"segments": [{"hi_speak": "रसूल ने फरमाया", "ar_display": "قَالَ رَسُولُ", "hi_display": "रसूल ने", "en_display": "Messenger said"}]}

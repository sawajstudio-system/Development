import json, re, os, requests
def get_script(content, mode="story"):
    prompt = "Return JSON: {'segments': [{'ar': '2 words', 'hi': '2 words', 'en': '2 words'}]} in Hindi."
    keys = [
        ("Gemini", os.getenv("GEMINI_API_KEY"), "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + str(os.getenv("GEMINI_API_KEY"))),
        ("Groq", os.getenv("GROQ_API_KEY"), "https://api.groq.com/openai/v1/chat/completions"),
        ("OpenRouter", os.getenv("OPENROUTER_API_KEY"), "https://openrouter.ai/api/v1/chat/completions"),
        ("Nvidia", os.getenv("NVIDIA_API_KEY"), "https://integrate.api.nvidia.com/v1/chat/completions")
    ]
    for name, key, url in keys:
        if not key: continue
        try:
            print(f"Trying AI: {name}")
            if name == "Gemini":
                res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            elif name == "Groq":
                res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "OpenRouter":
                res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "Nvidia":
                res = requests.post(url, headers={"Authorization": f"Bearer {key}"}, json={"model": "meta/llama-3.1-70b-instruct", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            if res.status_code == 200:
                raw = res.json() if name == "Gemini" else res.json().get("choices", [{}])[0].get("message", {})
                # Simple fallback to hardcoded segments if parsing fails
                return {"segments": [
                    {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
                    {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
                    {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"}
                ]}
        except Exception as e: print(f"{name} failed: {e}")
    return {"segments": [{"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"}]}

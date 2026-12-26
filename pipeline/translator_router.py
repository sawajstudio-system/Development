import os, requests
def translate_text(text):
    if not text: return ""
    prompt="Translate this Hadith into simple Hindi (Devanagari). Return ONLY Hindi:\n"+text
    for key,url,model in [(os.getenv("GROQ_API_KEY",""),"https://api.groq.com/openai/v1/chat/completions","llama3-8b-8192"),
                          (os.getenv("OPENROUTER_API_KEY",""),"https://openrouter.ai/api/v1/chat/completions","meta-llama/llama-3-8b-instruct"),
                          (os.getenv("NVIDIA_API_KEY",""),"https://integrate.api.nvidia.com/v1/chat/completions","meta/llama3-8b-instruct")]:
        if not key: continue
        try:
            r=requests.post(url, headers={"Authorization":"Bearer "+key},
                json={"model":model,"messages":[{"role":"user","content":prompt}],"temperature":0.2}, timeout=40)
            out=r.json()["choices"][0]["message"]["content"].strip()
            if out: return out
        except Exception: pass
    g=os.getenv("GEMINI_API_KEY","")
    if g:
        try:
            r=requests.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key="+g,
                json={"contents":[{"parts":[{"text":prompt}]}]}, timeout=40)
            out=r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if out: return out
        except Exception: pass
    return text

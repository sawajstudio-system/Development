import random
import re
import requests
import config

FALLBACK_HADEES = [
    {"text": "Actions are judged by intentions.", "source": "Sahih al-Bukhari 1"},
    {"text": "The best among you are those with the best character.", "source": "Sahih al-Bukhari 6029"},
]

def _parse(raw: str):
    tm = re.search(r"TEXT:\s*(.+)", raw, re.I)
    sm = re.search(r"SOURCE:\s*(.+)", raw, re.I)
    if not tm:
        return None
    return {
        "text": tm.group(1).strip()[:260],
        "source": sm.group(1).strip()[:80] if sm else "Hadees",
    }

def fetch_hadees(count: int = 1, lang: str = "urdu-hindi") -> list[dict]:
    prompt = f"One short Hadees in {lang} as:\nTEXT: ...\nSOURCE: ..."
    providers = []
    if config.GEMINI_API_KEY:
        providers.append((
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={config.GEMINI_API_KEY}",
            {},
            {"contents": [{"parts": [{"text": prompt}]}]},
            lambda d: d["candidates"][0]["content"]["parts"][0]["text"],
        ))
    if config.GROQ_API_KEY:
        providers.append((
            "https://api.groq.com/openai/v1/chat/completions",
            {"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            {"model": "llama-3.1-8b-instant",
             "messages": [{"role": "user", "content": prompt}],
             "max_tokens": 180},
            lambda d: d["choices"][0]["message"]["content"],
        ))
    results = []
    for url, headers, payload, extractor in providers:
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=20)
            if r.ok:
                parsed = _parse((extractor(r.json()) or "").strip())
                if parsed:
                    results.append(parsed)
                    if len(results) >= count:
                        return results[:count]
        except Exception:
            continue
    if results:
        return results[:count]
    pool = FALLBACK_HADEES[:]
    random.shuffle(pool)
    return [dict(pool[i % len(pool)]) for i in range(max(1, count))]

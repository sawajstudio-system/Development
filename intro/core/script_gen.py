import os
import random
import requests

BRAND_NAME = "Sawaj Studio"

ANGLES = [
    "Prime-time cinema energy",
    "Ultra-clean flagship precision",
    "Instant global hub impact",
    "Bold dark-mode storytelling",
    "Next-gen creator flagship",
    "Sharp sound, zero friction",
]

MEDIA_QUERIES = [
    "abstract dark neon particles",
    "luxury cinema light streaks",
    "futuristic glass waves dark",
    "minimalist studio laser grid",
]


def build_run_brief() -> dict:
    angle = random.choice(ANGLES)
    code = random.randint(1000, 9999)
    return {
        "brand": BRAND_NAME,
        "angle": angle,
        "headline": f"{BRAND_NAME} // {code}",
        "query": random.choice(MEDIA_QUERIES),
    }


def generate_intro_script(brief: dict) -> str:
    angle = brief["angle"]
    prompt = (
        f"Write a razor-sharp, 10-second flagship brand intro voiceover for {BRAND_NAME}. "
        f"Vibe: {angle} (inspired by Apple clarity, Netflix drama, Google speed, Amazon scale). "
        f"Always mention {BRAND_NAME}. Return only 1-2 short spoken lines."
    )

    providers = [
        ("gemini", "GEMINI_API_KEY", lambda k: requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45,
        )),
        ("groq", "GROQ_API_KEY", lambda k: requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {k}"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
        ("openrouter", "OPENROUTER_API_KEY", lambda k: requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {k}"},
            json={"model": "meta-llama/llama-3.3-70b-instruct:free", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
        ("cohere", "COHERE_API_KEY", lambda k: requests.post(
            "https://api.cohere.com/v2/chat",
            headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"},
            json={"model": "command-a-03-2025", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
        ("nvidia", "NVIDIA_API_KEY", lambda k: requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {k}"},
            json={"model": "meta/llama-3.1-70b-instruct", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
    ]

    for name, env_key, fn in providers:
        key = os.getenv(env_key, "").strip()
        if not key:
            continue
        try:
            r = fn(key)
            if not r.ok:
                continue
            data = r.json()
            if name == "gemini":
                txt = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
            elif name == "cohere":
                txt = data.get("message", {}).get("content", [{}])[0].get("text", "")
            else:
                txt = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            txt = (txt or "").strip()
            if txt:
                if BRAND_NAME.lower() not in txt.lower():
                    txt = f"{BRAND_NAME}. {txt}"
                print(f"LLM_USED={name}")
                return txt
        except Exception as e:
            print(f"LLM_FAIL {name}: {e}")

    cf_acc = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_tok = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if cf_acc and cf_tok:
        try:
            r = requests.post(
                f"https://api.cloudflare.com/client/v4/accounts/{cf_acc}/ai/run/@cf/meta/llama-3.1-8b-instruct",
                headers={"Authorization": f"Bearer {cf_tok}"},
                json={"messages": [{"role": "user", "content": prompt}]},
                timeout=45,
            )
            txt = (r.json().get("result", {}).get("response", "") if r.ok else "").strip()
            if txt:
                if BRAND_NAME.lower() not in txt.lower():
                    txt = f"{BRAND_NAME}. {txt}"
                print("LLM_USED=cloudflare")
                return txt
        except Exception as e:
            print(f"LLM_FAIL cloudflare: {e}")

    print("LLM_USED=fallback_static")
    return f"{BRAND_NAME}. {angle}. Everything starts here."

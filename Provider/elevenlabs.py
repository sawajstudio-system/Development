import json, os, urllib.request

def text_to_speech(text: str, voice_id: str | None = None, model_id: str = "eleven_multilingual_v2") -> bytes:
    api_key = (os.getenv("ELEVENLABS_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY not set")
    vid = (voice_id or os.getenv("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM").strip()
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}"
    body = json.dumps({"text": (text or "").strip(), "model_id": model_id}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"}, method="POST")
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()

def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return text_to_speech(text=text, voice_id=kwargs.get("voice_id"), model_id=kwargs.get("model_id", "eleven_multilingual_v2"))

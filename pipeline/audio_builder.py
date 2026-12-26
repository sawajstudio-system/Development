import os, pathlib, subprocess, requests
def build_audio(text, out="audio.mp3"):
    clean=(text or "").strip() or "बिस्मिल्लाहिर्रहमानिर्रहीम"
    e=os.getenv("ELEVENLABS_API_KEY","")
    if e:
        try:
            r=requests.post("https://api.elevenlabs.io/v1/text-to-speech/21m00"+"Tcm4TlvDq8ikWAM",
                headers={"xi-api-key":e,"Content-Type":"application/json"}, json={"text":clean,"model_id":"eleven_multilingual_v2"}, timeout=90)
            if r.content: pathlib.Path(out).write_bytes(r.content); return out
        except Exception: pass
    for v in ["hi-IN-MadhurNeural","hi-IN-SwaraNeural"]:
        try:
            subprocess.run(["edge-tts","--voice",v,"--text",clean,"--write-media",out], check=True)
            if pathlib.Path(out).exists() and pathlib.Path(out).stat().st_size>0: return out
        except Exception: pass
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t","10",out], check=True)
    return out

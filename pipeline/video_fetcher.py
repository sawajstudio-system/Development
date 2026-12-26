import os, requests, random, subprocess
def fetch_background_video(out="bg.mp4", res="1080:1920"):
    w,h=res.split(":")
    pk=os.getenv("PEXELS_API_KEY","")
    if pk:
        try:
            r=requests.get("https://api.pexels.com/videos/search", headers={"Authorization":pk},
                params={"query":"mosque interior golden","per_page":10,"orientation":"portrait" if int(h)>int(w) else "landscape"}, timeout=25)
            if r.ok and r.json().get("videos"):
                v=random.choice(r.json()["videos"])
                url=sorted(v["video_files"], key=lambda x:x.get("height",0), reverse=True)[0]["link"]
                with requests.get(url, stream=True, timeout=60) as resp:
                    with open(out,"wb") as f:
                        for ch in resp.iter_content(1024*256):
                            if ch: f.write(ch)
                return out
        except Exception: pass
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",f"gradients=s={w}x{h}:c0=0x1a0d04:c1=0x8a5200:d=30:r=30","-t","30",out], check=True)
    return out

import requests, random, os, subprocess, time
from config9.paths3 import TEMP_DIR
def get_videos(mode="story"):
    # Updated logic: Story=2, Short=4, Long=8
    num = {"story": 2, "short": 4, "long": 8}.get(mode, 2)
    queries = ["mosque cinematic", "islamic calligraphy", "quran on stand", "praying muslim", "islamic architecture", "quran recitation", "nature islamic", "mosque sunset"]
    random.shuffle(queries)
    downloaded = []
    
    for i in range(num):
        out_path = TEMP_DIR / f"stock_{i}.mp4"
        for attempt in range(3):
            try:
                headers = {"Authorization": os.getenv("PEXELS_API_KEY")}
                url = f"https://api.pexels.com/videos/search?query={queries[i % len(queries)]}&orientation=portrait&per_page=1"
                resp = requests.get(url, headers=headers, timeout=30)
                if resp.status_code == 200:
                    for vid in resp.json().get("videos", []):
                        for vfile in vid.get("video_files", []):
                            if vfile.get("width", 0) >= 1080:
                                v_resp = requests.get(vfile["link"], stream=True, timeout=30)
                                with open(out_path, 'wb') as f:
                                    for chunk in v_resp.iter_content(chunk_size=1024*1024): f.write(chunk)
                                downloaded.append(str(out_path))
                                break
                    if str(out_path) in downloaded: break
            except Exception as e:
                print(f"Download failed: {e}")
                time.sleep(2)
    
    if not downloaded:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=30:d=10", "-c:v", "libx264", str(TEMP_DIR / "fallback.mp4")], check=True)
        downloaded.append(str(TEMP_DIR / "fallback.mp4"))
    
    # If we couldn't download enough, duplicate what we have
    while len(downloaded) < num: 
        downloaded.append(downloaded[0])
    
    return downloaded

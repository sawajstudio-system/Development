import subprocess, os, random, shutil
THEMES=[{"c0":"0x1a0d04","c1":"0x8a5200","border":"0xffb300","accent":"0xFFD166"},
        {"c0":"0x061229","c1":"0x0d47a1","border":"0x00c8ff","accent":"0x66FFFF"},
        {"c0":"0x041a14","c1":"0x0b6b4f","border":"0x00e5a0","accent":"0x66FFCC"}]
def _ff_font():
    for p in ["fonts_local/Mukta-Bold.ttf","fonts_local/NotoSansDevanagari.ttf"]:
        if os.path.exists(p): return "fontfile="+p
    return "font='DejaVu Sans'"
def render_final(bg, mp3, ass, dur, out, logo=None, meta=None, serial=None, res="1080:1920"):
    w,h=res.split(":"); fo=_ff_font(); theme=random.choice(THEMES)
    open("hud_b.txt","w").write("SAWAJ STUDIO")
    if serial: open("hud_s.txt","w").write(serial.get("label",""))
    if meta: open("hud_k.txt","w").write(str(meta.get("book",""))[:24]+" #"+str(meta.get("hadith_no","")))
    vf=[f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
        "eq=brightness=-0.08:contrast=1.12:saturation=1.14","vignette=PI/4.5",
        f"drawtext={fo}:textfile=hud_b.txt:fontcolor=white:fontsize=30:x=36:y=36:box=1:boxcolor=black@0.45:boxborderw=8"]
    if os.path.exists("hud_s.txt"): vf.append(f"drawtext={fo}:textfile=hud_s.txt:fontcolor={theme['accent']}:fontsize=22:x=36:y=76:box=1:boxcolor=black@0.55:boxborderw=6")
    if os.path.exists("hud_k.txt"): vf.append(f"drawtext={fo}:textfile=hud_k.txt:fontcolor={theme['accent']}:fontsize=22:x=w-tw-36:y=40:box=1:boxcolor=black@0.45:boxborderw=6")
    vf.append(f"ass={ass}:fontsdir=fonts_local"); vf=",".join(vf)
    try:
        subprocess.run(["ffmpeg","-y","-stream_loop","-1","-i",bg,"-i",mp3,"-t",str(dur),"-vf",vf,
            "-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","160k","-shortest",out], check=True)
        return out
    except Exception as e: print("[Render]",e)
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",f"color=c=0x1a0d04:s={w}x{h}:d={dur}:r=30","-i",mp3,"-t",str(dur),
        "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-shortest",out], check=True)
    return out
def normalize_clip(inp,out,res="1080:1920"):
    w,h=res.split(":")
    try: has_a=subprocess.check_output(["ffprobe","-v","error","-select_streams","a","-show_entries","stream=codec_type","-of","csv=p=0",inp]).decode().strip()
    except Exception: has_a=""
    vf=f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,fps=30,format=yuv420p"
    try:
        if has_a:
            subprocess.run(["ffmpeg","-y","-i",inp,"-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","128k","-shortest",out], check=True)
        else:
            subprocess.run(["ffmpeg","-y","-i",inp,"-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-vf",vf,"-map","0:v","-map","1:a","-t","5","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-shortest",out], check=True)
        return out
    except Exception as e:
        print("[Norm]",e); shutil.copy2(inp,out); return out
def render_fallback_clip(kind,dur,out,meta=None,logo=None,serial=None,res="1080:1920",text=""):
    w,h=res.split(":"); theme=random.choice(THEMES); fo=_ff_font()
    if kind=="intro" and meta:
        t1="Kitab: "+str(meta.get("book","")); t2="Imam: "+str(meta.get("imam","")); t3="Hadis No: "+str(meta.get("hadith_no",""))
    else:
        t1=text or {"outro":"ALLAH HAFIZ","cta":"FOLLOW SHARE"}.get(kind,kind); t2=""; t3=""
    open(out+"_1.txt","w").write(t1); open(out+"_2.txt","w").write(t2); open(out+"_3.txt","w").write(t3)
    label=(serial or {}).get("label","")
    if label: open(out+"_s.txt","w").write(label)
    vf=[f"gradients=s={w}x{h}:c0={theme['c0']}:c1={theme['c1']}:d={dur}:r=30",
        f"drawbox=x=55:y={int(int(h)*0.60)}:w={int(int(w)*0.90)}:h={int(int(h)*0.30)}:color=0x050a18@0.82:t=fill",
        f"drawbox=x=55:y={int(int(h)*0.60)}:w={int(int(w)*0.90)}:h={int(int(h)*0.30)}:color={theme['border']}@0.95:t=4",
        f"drawtext={fo}:textfile={out}_1.txt:fontcolor={theme['accent']}:fontsize=46:x=(w-text_w)/2:y={int(int(h)*0.63)}",
        f"drawtext={fo}:textfile={out}_2.txt:fontcolor=white:fontsize=42:x=(w-text_w)/2:y={int(int(h)*0.70)}",
        f"drawtext={fo}:textfile={out}_3.txt:fontcolor=0xFFD166:fontsize=42:x=(w-text_w)/2:y={int(int(h)*0.77)}",
        f"drawtext={fo}:text='SAWAJ STUDIO':fontcolor=white:fontsize=36:x=(w-text_w)/2:y={int(int(h)*0.92)}"]
    if label: vf.append(f"drawtext={fo}:textfile={out}_s.txt:fontcolor=white:fontsize=28:x=42:y=42:box=1:boxcolor=black@0.55:boxborderw=8")
    vf=",".join(vf)
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",vf,"-f","lavfi","-i",f"sine=frequency=550:sample_rate=44100:duration={dur}",
        "-t",str(dur),"-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-shortest",out], check=True)
    return out

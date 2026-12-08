import subprocess
from pathlib import Path
from config.paths import track_used

def render_final_mp4(bg_file, overlays, voice_file, music_file, out_path, width, height, fps, duration, crf=22) -> bool:
    cmd = ["ffmpeg", "-y"]
    if bg_file and Path(bg_file).exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(bg_file)])
    else:
        cmd.extend(["-f", "lavfi", "-i", f"color=c=0x101820:s={width}x{height}:r={fps}:d={duration}"])

    valid_ov = [(str(o[0]), float(o[1]), float(o[2])) for o in (overlays or []) if o[0] and Path(o[0]).exists()]
    for p, _, _ in valid_ov:
        cmd.extend(["-loop", "1", "-t", str(duration), "-i", p])

    idx = 1 + len(valid_ov)
    v_idx = idx if (voice_file and Path(voice_file).exists()) else None
    if v_idx is not None:
        cmd.extend(["-i", str(voice_file)])
        idx += 1
    m_idx = idx if (music_file and Path(music_file).exists()) else None
    if m_idx is not None:
        cmd.extend(["-i", str(music_file)])
        idx += 1

    filters = [f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps}[vbase]"]
    cur = "vbase"
    for i, (_, t0, t1) in enumerate(valid_ov):
        nxt = f"vov{i}"
        filters.append(f"[{cur}][{1+i}:v]overlay=0:0:enable='between(t,{round(t0,3)},{round(t1,3)})':shortest=1[{nxt}]")
        cur = nxt

    if v_idx is not None and m_idx is not None:
        filters.append(f"[{v_idx}:a]volume=1.0[va];[{m_idx}:a]volume=0.20[ma];[va][ma]amix=inputs=2:duration=first[aout]")
    elif v_idx is None and m_idx is None:
        cmd.extend(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"])
        filters.append(f"[{idx}:a]atrim=0:{duration},asetpts=PTS-STARTPTS[aout]")

    cmd.extend(["-filter_complex", ";".join(filters), "-map", f"[{cur}]"])
    if (v_idx is not None and m_idx is not None) or (v_idx is None and m_idx is None):
        cmd.extend(["-map", "[aout]"])
    elif v_idx is not None:
        cmd.extend(["-map", f"{v_idx}:a"])
    else:
        cmd.extend(["-map", f"{m_idx}:a"])

    cmd.extend(["-t", str(duration), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path)])
    ok = subprocess.run(cmd, capture_output=True).returncode == 0 and Path(out_path).exists()
    if ok:
        track_used("engine/ffmpeg_render_worker.py")
    return ok

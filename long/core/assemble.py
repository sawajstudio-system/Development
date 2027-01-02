import asyncio
import json
import random
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, features

from core.gdrive_pull import download_random_clip_from_folder
from core.media_fresh import fetch_fresh_background_image as fetch_fresh_background, fetch_fresh_music, mix_voice_and_bgm, pick_font
from core.story_gen import build_long_acts
from core.typing_2w import two_word_typing_steps


def _probe_duration(path: Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(json.loads(proc.stdout).get("format", {}).get("duration", 0.0))
    except Exception:
        return 0.0


def _shape_ar(text: str) -> str:
    if features.check("raqm"):
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


async def _edge_tts(text: str, out_mp3: Path, voice: str) -> bool:
    try:
        import edge_tts
        comm = edge_tts.Communicate(text=text, voice=voice, rate="-6%")
        await comm.save(str(out_mp3))
        return out_mp3.exists() and out_mp3.stat().st_size > 1000
    except Exception as e:
        print(f"EDGE_TTS_FAIL: {e}")
        return False


def _synth_segment_audio(text: str, out_m4a: Path, duration_sec: float, bgm_vol: float = 0.14) -> Path:
    voice = random.choice(["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"])
    raw_mp3 = out_m4a.with_name(f"raw_{out_m4a.stem}.mp3")
    got = asyncio.run(_edge_tts(text, raw_mp3, voice))
    if not got:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{duration_sec:.2f}", "-q:a", "5", str(raw_mp3)],
            capture_output=True, check=False,
        )
    bgm_mp3 = fetch_fresh_music(out_m4a.with_name(f"bgm_{out_m4a.stem}.mp3"), duration_sec)
    return mix_voice_and_bgm(raw_mp3, bgm_mp3, out_m4a, duration_sec, bgm_vol=bgm_vol)


def _normalize_clip(src_mp4: Path, dst_mp4: Path, max_sec: float | None = None) -> Path:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(src_mp4)],
        capture_output=True, text=True,
    )
    has_audio = bool(probe.stdout.strip())
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24,format=yuv420p"
    cmd = ["ffmpeg", "-y", "-i", str(src_mp4)]
    if max_sec:
        cmd += ["-t", f"{max_sec:.2f}"]
    if has_audio:
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", str(dst_mp4)]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", "-shortest", str(dst_mp4)]
    subprocess.run(cmd, capture_output=True, check=False)
    return dst_mp4


def _build_act_clip(act: dict, duration_sec: float, work_dir: Path, idx: int, bgm_vol: float = 0.14) -> Path:
    fdir = work_dir / f"frames_act_{idx}"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True, exist_ok=True)

    bg_img = fetch_fresh_background(work_dir, idx)
    overlay = Image.new("RGBA", (1080, 1920), (4, 6, 12, 175))
    base = Image.alpha_composite(bg_img.convert("RGBA"), overlay)

    font_cache = Path("long/assets/fonts")
    hdr_f = pick_font("latin", 36, font_cache)
    ar_f = pick_font("arabic", 52, font_cache)
    hi_f = pick_font("devanagari", 56, font_cache)
    en_f = pick_font("latin", 46, font_cache)

    fps = 4
    hi_steps = two_word_typing_steps(act["text"], duration_sec, fps=fps)
    ar_steps = two_word_typing_steps(_shape_ar(act["arabic"]), duration_sec, fps=fps)
    en_steps = two_word_typing_steps(act["english"], duration_sec, fps=fps)

    concat_lines = []
    for i, st in enumerate(hi_steps):
        canvas = base.copy()
        draw = ImageDraw.Draw(canvas)
        draw.text((64, 140), f"{act['label']}  •  {act['ref'][:28]}", font=hdr_f, fill=(250, 204, 21))

        rows = [
            (410, "ARABIC", ar_steps[i % len(ar_steps)]["items"], ar_f),
            (775, "HINDI", st["items"], hi_f),
            (1140, "ENGLISH", en_steps[i % len(en_steps)]["items"], en_f),
        ]
        for y_top, title, items, font in rows:
            draw.rounded_rectangle([64, y_top, 1016, y_top + 250], radius=28, fill=(12, 16, 28))
            draw.text((100, y_top + 22), title, font=hdr_f, fill=(148, 163, 184))
            x = 100
            for word, col in items[:2]:
                draw.text((x, y_top + 105), word, font=font, fill=col)
                bb = draw.textbbox((x, y_top + 105), word, font=font)
                x = max(x + 160, bb[2] + 36)

        fp = fdir / f"f_{i:04d}.png"
        canvas.convert("RGB").save(fp, quality=86)
        concat_lines.append(f"file '{fp.resolve()}'")
        concat_lines.append(f"duration {st['repeat'] / fps:.3f}")

    if concat_lines:
        concat_lines.append(f"file '{(fdir / f'f_{len(hi_steps)-1:04d}.png').resolve()}'")
    list_p = fdir / "list.txt"
    list_p.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    audio_m4a = _synth_segment_audio(act["text"], work_dir / f"act_{idx}.m4a", duration_sec, bgm_vol=bgm_vol)
    out_mp4 = work_dir / f"act_{idx}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_p),
            "-i", str(audio_m4a),
            "-t", f"{duration_sec:.2f}",
            "-vf", "scale=1080:1920,fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
            "-shortest", str(out_mp4),
        ],
        capture_output=True, check=False,
    )
    return out_mp4


def assemble_long_video(out_dir: Path, bgm_vol: float = 0.14) -> Path:
    work = out_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    final_mp4 = out_dir / "sawaj_studio_long_3_5m.mp4"

    parts: list[Path] = []
    raw_intro = download_random_clip_from_folder("VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID", work / "raw_intro.mp4")
    if raw_intro:
        parts.append(_normalize_clip(raw_intro, work / "norm_intro.mp4", max_sec=4.0))

    raw_engage = download_random_clip_from_folder("VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID", work / "raw_engage.mp4")
    raw_outro = download_random_clip_from_folder("VIDEO_RENDER_GDRIVE_F_OUTRO_VIDEOS_ID", work / "raw_outro.mp4")

    intro_dur = _probe_duration(parts[0]) if parts else 0.0
    engage_dur = 3.0 if raw_engage else 0.0
    outro_dur = 2.0 if raw_outro else 0.0

    acts = build_long_acts()
    remaining = max(175.0, 240.0 - intro_dur - engage_dur - outro_dur)
    act_dur = remaining / 4.0

    parts.append(_build_act_clip(acts[0], act_dur, work, 1, bgm_vol=bgm_vol))
    parts.append(_build_act_clip(acts[1], act_dur, work, 2, bgm_vol=bgm_vol))
    if raw_engage:
        parts.append(_normalize_clip(raw_engage, work / "norm_engage.mp4", max_sec=3.0))
    parts.append(_build_act_clip(acts[2], act_dur, work, 3, bgm_vol=bgm_vol))
    parts.append(_build_act_clip(acts[3], act_dur, work, 4, bgm_vol=bgm_vol))
    if raw_outro:
        parts.append(_normalize_clip(raw_outro, work / "norm_outro.mp4", max_sec=2.0))

    concat_list = work / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in parts if p.exists() and p.stat().st_size > 0) + "\n", encoding="utf-8")

    merged = work / "merged.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", str(merged),
        ],
        capture_output=True, check=False,
    )

    total_dur = _probe_duration(merged)
    print(f"MERGED_DUR={total_dur:.2f}s")
    if total_dur > 300.0:
        subprocess.run(["ffmpeg", "-y", "-i", str(merged), "-t", "298", "-c", "copy", str(final_mp4)], capture_output=True, check=False)
    else:
        final_mp4.write_bytes(merged.read_bytes())

    print(f"FINAL_LONG_DUR={_probe_duration(final_mp4):.2f}s")
    return final_mp4

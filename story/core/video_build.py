import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, features

from core.media_fresh import fetch_fresh_background, fetch_fresh_music, mix_voice_and_bgm, pick_font
from core.tts_hindi import probe_duration
from core.typing_2w import two_word_typing_steps


def _shape_ar(text: str) -> str:
    if features.check("raqm"):
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def build_story_video(hadees: dict, audio_path: Path, output_mp4: Path, bgm_vol: float = 0.14) -> Path:
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    fdir = output_mp4.parent / "frames_2w"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True, exist_ok=True)

    bg_img, bg_video = fetch_fresh_background(output_mp4.parent)
    overlay = Image.new("RGBA", (1080, 1920), (4, 6, 12, 175))
    base = Image.alpha_composite(bg_img.convert("RGBA"), overlay)

    dur = max(40.0, min(55.0, probe_duration(audio_path) if audio_path.exists() else 48.0))
    fps = 4
    steps = two_word_typing_steps(hadees["narration"], dur, fps=fps)

    font_cache = Path("story/assets/fonts")
    hdr_f = pick_font("latin", 38, font_cache)
    ar_f = pick_font("arabic", 54, font_cache)
    hi_f = pick_font("devanagari", 58, font_cache)
    en_f = pick_font("latin", 48, font_cache)

    ar_shaped = _shape_ar(hadees["arabic"])
    ar_steps = two_word_typing_steps(ar_shaped, dur, fps=fps)
    en_steps = two_word_typing_steps(hadees["english"], dur, fps=fps)

    concat_lines = []
    for i, st in enumerate(steps):
        canvas = base.copy()
        draw = ImageDraw.Draw(canvas)
        draw.text((64, 150), f"Sawaj Studio  •  {hadees['ref'][:32]}", font=hdr_f, fill=(250, 204, 21))

        ar_items = ar_steps[i % len(ar_steps)]["items"]
        hi_items = st["items"]
        en_items = en_steps[i % len(en_steps)]["items"]

        for y_top, title, items, font in [
            (420, "ARABIC", ar_items, ar_f),
            (780, "HINDI", hi_items, hi_f),
            (1140, "ENGLISH", en_items, en_f),
        ]:
            draw.rounded_rectangle([64, y_top, 1016, y_top + 250], radius=28, fill=(12, 16, 28))
            draw.text((100, y_top + 24), title, font=hdr_f, fill=(148, 163, 184))
            x = 100
            for word, col in items[:2]:
                draw.text((x, y_top + 105), word, font=font, fill=col)
                bb = draw.textbbox((x, y_top + 105), word, font=font)
                x = max(x + 160, bb[2] + 36)

        fp = fdir / f"f_{i:04d}.png"
        canvas.convert("RGB").save(fp, quality=88)
        concat_lines.append(f"file '{fp.resolve()}'")
        concat_lines.append(f"duration {st['repeat'] / fps:.3f}")

    if concat_lines:
        concat_lines.append(f"file '{(fdir / f'f_{len(steps)-1:04d}.png').resolve()}'")
    list_p = fdir / "list.txt"
    list_p.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    overlay_video = output_mp4.parent / "overlay_2w.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_p),
            "-t", f"{dur:.2f}",
            "-vf", "scale=1080:1920,fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            str(overlay_video),
        ],
        capture_output=True,
        check=False,
    )

    bgm_mp3 = fetch_fresh_music(output_mp4.parent / "bgm_fresh.mp3", dur)
    mixed_audio = mix_voice_and_bgm(audio_path, bgm_mp3, output_mp4.parent / "mixed_audio.m4a", dur, bgm_vol=bgm_vol)

    if bg_video and bg_video.exists():
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-stream_loop", "-1", "-i", str(bg_video),
                "-i", str(overlay_video),
                "-i", str(mixed_audio),
                "-filter_complex",
                "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=8,eq=brightness=-0.22[bg];"
                "[1:v]colorkey=0x090C14:0.08:0.04[fg];"
                "[bg][fg]overlay=0:0:shortest=1,format=yuv420p[outv]",
                "-map", "[outv]", "-map", "2:a",
                "-t", f"{dur:.2f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "23",
                "-c:a", "aac", "-b:a", "128k",
                str(output_mp4),
            ],
            capture_output=True,
            check=False,
        )
    if not output_mp4.exists() or output_mp4.stat().st_size < 5000:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(overlay_video),
                "-i", str(mixed_audio),
                "-t", f"{dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                str(output_mp4),
            ],
            capture_output=True,
            check=False,
        )
    print(f"FINAL_VIDEO_DUR={probe_duration(output_mp4):.2f}s")
    return output_mp4

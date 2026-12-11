import random
from config9.paths3 import TEMP_DIR, track_used
from video_main26.ass_builder_worker2 import pick_dynamic_fonts
from video_main26.caption_worker3 import normalize_two_words

def _fmt_ass_time(sec: float) -> str:
    s = max(0.0, float(sec))
    hrs = int(s // 3600)
    mins = int((s % 3600) // 60)
    rem = s % 60
    return f"{hrs}:{mins:02d}:{rem:05.2f}"

def _typing_events(phrase: str, start_s: float, end_s: float, prefix_tag: str) -> list:
    words = [w for w in (phrase or "").split() if w][:2]
    if not words:
        return []
    dur = max(0.25, end_s - start_s)
    step = dur / len(words)
    lines = []
    built = ""
    for i, w in enumerate(words):
        built = f"{built} {w}".strip()
        t0 = start_s + i * step
        t1 = end_s if i == len(words) - 1 else start_s + (i + 1) * step
        anim = "{\\fad(60,70)\\fscx82\\fscy82\\t(0,150,\\fscx106\\fscy106)\\t(150,260,\\fscx100\\fscy100)}"
        lines.append(f"Dialogue: 0,{_fmt_ass_time(t0)},{_fmt_ass_time(t1)},Default,,0,0,0,,{anim}{prefix_tag}{built}")
    return lines

def create_ass(segments: list, timings: list) -> str:
    track_used("engine12/step5_subtitle.py")
    ass_path = TEMP_DIR / "dynamic_text.ass"
    a_font, h_font, e_font = pick_dynamic_fonts()

    palettes = [
        ("00F5FF", "00FF9D", "4DEEEA"),
        ("00D7FF", "7CF4FF", "FFFFFF"),
        ("38BDF8", "FDE047", "A7F3D0"),
        ("67E8F9", "FCA5A5", "FDE68A"),
    ]
    random.shuffle(palettes)

    # BorderStyle=1 and BackColour=&H00000000 keep text clean with no boxes
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{h_font},68,&H00FFFFFF,&H000000FF,&H00050505,&H00000000,-1,0,0,0,100,100,1,0,1,4,2,2,60,60,260,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        for idx, seg in enumerate(segments or []):
            if idx >= len(timings):
                break
            t0 = timings[idx]["start"]
            t1 = timings[idx]["end"]
            c_ar, c_hi, c_en = palettes[idx % len(palettes)]

            ar_txt = normalize_two_words(seg.get("ar", ""), "")
            hi_txt = normalize_two_words(seg.get("hi", ""), "")
            en_txt = normalize_two_words(seg.get("en", ""), "")

            ar_tag = f"{{\\an5\\pos(540,860)\\fn{a_font}\\fs74\\c&H{c_ar}&}}"
            hi_tag = f"{{\\an5\\pos(540,975)\\fn{h_font}\\fs66\\c&H{c_hi}&}}"
            en_tag = f"{{\\an5\\pos(540,1085)\\fn{e_font}\\fs56\\c&H{c_en}&}}"

            for ev in _typing_events(ar_txt, t0, t1, ar_tag):
                f.write(ev + "\n")
            for ev in _typing_events(hi_txt, t0, t1, hi_tag):
                f.write(ev + "\n")
            for ev in _typing_events(en_txt, t0, t1, en_tag):
                f.write(ev + "\n")

    return str(ass_path)

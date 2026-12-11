import random
from config9.paths3 import TEMP_DIR, track_used

def _fmt_ass_time(sec: float) -> str:
    s = max(0.0, float(sec))
    hrs = int(s // 3600)
    mins = int((s % 3600) // 60)
    rem = s % 60
    return f"{hrs}:{mins:02d}:{rem:05.2f}"

def _limit_two_words(text: str) -> str:
    parts = [w for w in (text or "").replace("\\N", " ").split() if w]
    return " ".join(parts[:2])

def _typing_lines(phrase: str, start_s: float, end_s: float, style_prefix: str) -> list:
    words = [w for w in (phrase or "").split() if w][:2]
    if not words:
        return []
    dur = max(0.2, end_s - start_s)
    step = dur / len(words)
    events = []
    acc = ""
    for idx, w in enumerate(words):
        acc = f"{acc} {w}".strip()
        t0 = start_s + idx * step
        t1 = end_s if idx == len(words) - 1 else start_s + (idx + 1) * step
        # Typing reveal + subtle zoom-in + fade out, no box/border background
        fx = "{\\fad(70,90)\\fscx85\\fscy85\\t(0,140,\\fscx105\\fscy105)\\t(140,260,\\fscx100\\fscy100)}"
        events.append(f"Dialogue: 0,{_fmt_ass_time(t0)},{_fmt_ass_time(t1)},Default,,0,0,0,,{fx}{style_prefix}{acc}")
    return events

def create_ass(segments: list, timings: list) -> str:
    track_used("engine12/step5_subtitle.py")
    ass_path = TEMP_DIR / "dynamic_text.ass"

    ar_fonts = ["Noto Naskh Arabic", "Cairo"]
    hi_fonts = ["Mukta", "Noto Sans Devanagari"]
    en_fonts = ["Oswald", "Montserrat"]

    a_font = random.choice(ar_fonts)
    h_font = random.choice(hi_fonts)
    e_font = random.choice(en_fonts)

    palettes = [
        ("00F5FF", "00FF9D", "4DEEEA"),
        ("00D7FF", "7CF4FF", "FFFFFF"),
        ("38BDF8", "FDE047", "A7F3D0"),
        ("67E8F9", "FCA5A5", "FDE68A"),
    ]

    # BorderStyle=1 with BackColour=&H00000000 ensures zero boxes around text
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
        for i, seg in enumerate(segments or []):
            if i >= len(timings):
                break
            t_start = timings[i]["start"]
            t_end = timings[i]["end"]
            c_ar, c_hi, c_en = palettes[i % len(palettes)]

            ar_txt = _limit_two_words(seg.get("ar", ""))
            hi_txt = _limit_two_words(seg.get("hi", ""))
            en_txt = _limit_two_words(seg.get("en", ""))

            # Position 3 clean lines vertically without any boxes
            ar_prefix = f"{{\\an5\\pos(540,860)\\fn{a_font}\\fs74\\c&H{c_ar}&}}"
            hi_prefix = f"{{\\an5\\pos(540,975)\\fn{h_font}\\fs66\\c&H{c_hi}&}}"
            en_prefix = f"{{\\an5\\pos(540,1085)\\fn{e_font}\\fs56\\c&H{c_en}&}}"

            for line in _typing_lines(ar_txt, t_start, t_end, ar_prefix):
                f.write(line + "\n")
            for line in _typing_lines(hi_txt, t_start, t_end, hi_prefix):
                f.write(line + "\n")
            for line in _typing_lines(en_txt, t_start, t_end, en_prefix):
                f.write(line + "\n")

    return str(ass_path)

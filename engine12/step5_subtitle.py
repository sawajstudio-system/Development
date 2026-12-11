import random
from config9.paths3 import TEMP_DIR, track_used

def _fmt_ass(sec: float) -> str:
    s = max(0.0, float(sec))
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    r = s % 60
    return f"{h}:{m:02d}:{r:05.2f}"

def _two_words(text: str) -> list:
    return [w.strip() for w in (text or "").replace("\\N", " ").split() if w.strip()][:2]

def create_ass(segments: list, timings: list) -> str:
    track_used("engine12/step5_subtitle.py")
    ass_path = TEMP_DIR / "dynamic_text.ass"

    # Dynamic font selection per video
    ar_font = random.choice(["Noto Naskh Arabic", "Cairo"])
    hi_font = random.choice(["Mukta", "Noto Sans Devanagari"])
    en_font = random.choice(["Oswald", "Montserrat"])

    # Dynamic BGR color sets (Arabic, Hindi, English) + matching dot colors
    color_themes = [
        ("7CFFA0", "9314FF", "00C8FF"),
        ("00F5D4", "FF4D94", "FFD166"),
        ("64DFDF", "FF5D8F", "F9C74F"),
        ("80FFDB", "FF70A6", "FFE66D"),
    ]
    random.shuffle(color_themes)

    # Clean typography (BorderStyle=1, zero hard text boxes) + Vector Glass Pill layer below
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{hi_font},54,&H00FFFFFF,&H000000FF,&H000A0A0A,&H00000000,-1,0,0,0,100,100,0,0,1,2,1,4,70,70,100,1\n"
        "Style: GlassCard,Arial,20,&H4812141C,&H00000000,&H25FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,1,0,7,0,0,0,1\n\n"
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
            dur = max(0.30, t1 - t0)
            t_mid = t0 + (dur * 0.48)

            c_ar, c_hi, c_en = color_themes[idx % len(color_themes)]
            ar_w = _two_words(seg.get("ar", ""))
            hi_w = _two_words(seg.get("hi", ""))
            en_w = _two_words(seg.get("en", ""))

            s0 = _fmt_ass(t0)
            sm = _fmt_ass(t_mid)
            s1 = _fmt_ass(t1)

            # Layer 0: Subtle left-aligned translucent glass pills like screenshot (disappear when segment ends)
            pill_defs = [
                (940, 380, c_ar),
                (1055, 340, c_hi),
                (1170, 420, c_en),
            ]
            for py, pw, dot_col in pill_defs:
                # Rounded rectangle pill
                pill_draw = (
                    f"m 18 0 l {pw-18} 0 b {pw-8} 0 {pw} 8 {pw} 18 "
                    f"l {pw} 62 b {pw} 72 {pw-8} 80 {pw-18} 80 "
                    f"l 18 80 b 8 80 0 72 0 62 l 0 18 b 0 8 8 0 18 0"
                )
                f.write(f"Dialogue: 0,{s0},{s1},GlassCard,,0,0,0,,{{\\pos(68,{py})\\p1}}{pill_draw}{{\\p0}}\n")
                # Colored status dot inside left side of pill
                dot_draw = "m 12 0 b 19 0 24 5 24 12 b 24 19 19 24 12 24 b 5 24 0 19 0 12 b 0 5 5 0 12 0"
                f.write(f"Dialogue: 1,{s0},{s1},GlassCard,,0,0,0,,{{\\pos(92,{py+28})\\c&H{dot_col}&\\1a&H00&\\3a&HFF&\\p1}}{dot_draw}{{\\p0}}\n")

            # Layer 2: Word-by-word typing reveal (Word 1 -> Word 1 + Word 2) with zoom-in, zero missing words
            rows = [
                (980, ar_font, 60, c_ar, ar_w),
                (1095, hi_font, 52, c_hi, hi_w),
                (1210, en_font, 46, c_en, en_w),
            ]
            for ty, fn_name, f_size, col_hex, words in rows:
                if not words:
                    continue
                w1 = words[0]
                w_full = " ".join(words)
                anim1 = "{\\fscx85\\fscy85\\t(0,120,\\fscx104\\fscy104)\\t(120,220,\\fscx100\\fscy100)}"
                if len(words) == 1:
                    f.write(f"Dialogue: 2,{s0},{s1},Default,,0,0,0,,{anim1}{{\\an4\\pos(132,{ty})\\fn{fn_name}\\fs{f_size}\\c&H{col_hex}&}}{w1}\n")
                else:
                    f.write(f"Dialogue: 2,{s0},{sm},Default,,0,0,0,,{anim1}{{\\an4\\pos(132,{ty})\\fn{fn_name}\\fs{f_size}\\c&H{col_hex}&}}{w1}\n")
                    anim2 = "{\\fscx92\\fscy92\\t(0,120,\\fscx103\\fscy103)\\t(120,220,\\fscx100\\fscy100)}"
                    f.write(f"Dialogue: 2,{sm},{s1},Default,,0,0,0,,{anim2}{{\\an4\\pos(132,{ty})\\fn{fn_name}\\fs{f_size}\\c&H{col_hex}&}}{w_full}\n")

    return str(ass_path)

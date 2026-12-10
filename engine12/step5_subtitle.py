import random
from config9.paths3 import TEMP_DIR
def create_ass(segments, timings):
    ass_path = TEMP_DIR / "dynamic_text.ass"
    h_font = random.choice(["Mukta", "NotoSansDevanagari"])
    a_font = random.choice(["NotoNaskhArabic", "Cairo"])
    e_font = random.choice(["Oswald", "Montserrat"])
    header = f"[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,{e_font},70,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,3,1,80,10,200,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    colors = [("00FF00", "9314FF", "00D7FF"), ("FFFF00", "FF00FF", "00FFFF"), ("FFA500", "00CED1", "FF69B4")]
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        for i, seg in enumerate(segments):
            s_str = f"0:{int(timings[i]['start']//60):02d}:{timings[i]['start']%60:05.2f}"
            e_str = f"0:{int(timings[i]['end']//60):02d}:{timings[i]['end']%60:05.2f}"
            ar, hi, en = " ".join(seg.get("ar", "").split()[:2]), " ".join(seg.get("hi", "").split()[:2]), " ".join(seg.get("en", "").split()[:2])
            c = colors[i % len(colors)]
            anim = "{\\fad(200,200)\\t(0,150,\\fscx105\\fscy105)}"
            f.write(f"Dialogue: 0,{s_str},{e_str},Default,,0,0,0,,{anim}{{\\c&H{c[0]}&\\fn{a_font}}}● {ar}\\N{anim}{{\\c&H{c[1]}&\\fn{h_font}}}● {hi}\\N{anim}{{\\c&H{c[2]}&\\fn{e_font}}}● {en}\n")
    return str(ass_path)

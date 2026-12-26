import subprocess
def get_audio_duration(mp3):
    try: return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",mp3]).decode().strip())
    except Exception: return 10.0
PALETTE=["&H00A5FF&","&HFFFF00&","&HFFAA00&","&HC800FF&","&H78FF50&","&H3CDCFF&","&H465AFF&","&HFF5AB4&","&H66FFCC&","&HFF7090&","&H00E5FF&","&HFFD700&"]
def make_ass(chunks, dur, reps=1, res="1080:1920", main_dur=None, ass_path="cap.ass"):
    rw,rh=int(res.split(":")[0]),int(res.split(":")[1])
    n=max(1,len(chunks)); weights=[max(2.5,len(str(c.get("hi","")))+len(str(c.get("en","")))*0.6+len(str(c.get("ar","")))*0.4) for c in chunks]; tw=sum(weights)
    def ts(t):
        h=int(t//3600); m=int((t%3600)//60); s=t%60
        return "%d:%02d:%05.2f"%(h,m,s)
    is_p=rh>=rw; x_dot,x_text,x_line,line_w=(90,148,85,rw-170) if is_p else (150,210,145,rw-290)
    y0=int(rh*(0.16 if is_p else 0.14)); gap=138 if is_p else 112; fs_ar,fs_hi,fs_en=(46,46,42) if is_p else (44,42,40)
    lines=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {rw}",f"PlayResY: {rh}","WrapStyle: 2","ScaledBorderAndShadow: yes","",
        "[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Ar,Amiri,{fs_ar},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,4,20,20,0,1",
        f"Style: Hi,Mukta,{fs_hi},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,4,20,20,0,1",
        f"Style: En,Playfair Display,{fs_en},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,4,20,20,0,1",
        "Style: Dot,DejaVu Sans,40,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,5,20,20,0,1",
        "Style: GlowLine,Arial,10,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,7,20,20,0,1","",
        "[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    def trim3(s): ws=str(s).split(); return " ".join(ws[:3])
    t=0.0; limit=main_dur or dur*reps; ci=0
    def row(st,en,y,txt,style,tc,dc,c1,c2,c3):
        if not txt: return
        lines.append("Dialogue: 3,%s,%s,Dot,,0,0,0,,{\\an5\\pos(%d,%d)\\c%s\\3c&H000000&\\blur1.5\\fad(60,60)}●"%(ts(st),ts(en),x_dot,y+26,dc))
        lines.append("Dialogue: 2,%s,%s,%s,,0,0,0,,{\\an4\\pos(%d,%d)\\c%s\\3c&H151515&\\fad(60,60)}%s"%(ts(st),ts(en),style,x_text,y+26,tc,txt))
        ly=y+78; sw=line_w//3
        for si,sc in enumerate([c1,c2,c3]):
            sx=x_line+si*sw
            lines.append("Dialogue: 0,%s,%s,GlowLine,,0,0,0,,{\\an7\\pos(%d,%d)\\c%s\\3c%s\\bord2\\blur3\\fad(60,60)}{\\p1}m 0 0 l %d 0 %d 4 0 4{\\p0}"%(ts(st),ts(en),sx,ly,sc,sc,sw,sw))
    for _ in range(reps):
        for idx,c in enumerate(chunks):
            d=max(0.55,dur*(weights[idx]/tw)); st,en=t,t+d
            if st>=limit: break
            if en>limit: en=limit
            cols=[PALETTE[(ci+k)%len(PALETTE)] for k in range(11)]; ci+=1
            row(st,en,y0,trim3(c.get("ar","")),"Ar",cols[0],cols[1],cols[2],cols[3],cols[4])
            row(st,en,y0+gap,trim3(c.get("hi","")),"Hi",cols[5],cols[6],cols[7],cols[8],cols[9])
            row(st,en,y0+gap*2,trim3(c.get("en","")),"En",cols[10],cols[1],cols[2],cols[3],cols[4])
            t=en
            if t>=limit: break
    open(ass_path,"w",encoding="utf-8").write("\n".join(lines))
    return ass_path,t

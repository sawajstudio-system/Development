import os, sys, math, subprocess, pathlib, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core.asset_sync import sync_assets
from core.gdrive_upload import upload_to_gdrive, download_latest
from core.notify_telegram import send_telegram_message
from core.serial_manager import get_next_serial
from pipeline.hadis_fetcher import fetch_hadis
from pipeline.translator_router import translate_text
from pipeline.audio_builder import build_audio
from pipeline.video_fetcher import fetch_background_video
from pipeline.caption_lanes import make_ass, get_audio_duration
from pipeline.scene_renderer import render_final, normalize_clip, render_fallback_clip
def main():
    sync_assets()
    clips_n=int(os.getenv("HADITH_CLIPS","2"))
    target=float(os.getenv("TARGET_DURATION","55"))
    res=os.getenv("RESOLUTION","1080:1920")
    gdf=os.getenv("GDRIVE_FOLDER_ID","")
    name=os.getenv("FACTORY_NAME","Hadis")
    serial=get_next_serial()
    bg=fetch_background_video("bg.mp4",res)
    per=max(8.0,(target-10.0)/clips_n); norms=[]; first_meta=None
    for i in range(clips_n):
        h=fetch_hadis()
        if i==0: first_meta=h
        hi=translate_text(h.get("english",""))
        mp3=build_audio(hi,f"voice_{i}.mp3")
        adur=get_audio_duration(mp3)
        hi_c=[" ".join(hi.split()[j:j+3]) for j in range(0,len(hi.split()),3)]
        ar_c=[" ".join(h.get("arabic","").split()[j:j+3]) for j in range(0,len(h.get("arabic","").split()),3)]
        en_c=[" ".join(h.get("english","").split()[j:j+3]) for j in range(0,len(h.get("english","").split()),3)]
        n=max(len(hi_c),len(ar_c),len(en_c))
        chunks=[{"ar":ar_c[k] if k<len(ar_c) else "", "hi":hi_c[k] if k<len(hi_c) else "", "en":en_c[k] if k<len(en_c) else ""} for k in range(n)]
        ass,_=make_ass(chunks,adur,reps=max(1,int(math.ceil(per/max(adur,1)))),res=res,main_dur=per,ass_path=f"cap_{i}.ass")
        raw=f"main_{i}.mp4"
        render_final(bg,mp3,ass,per,raw,logo=None,meta=h,serial=serial,res=res)
        norm=f"norm_{i}.mp4"; normalize_clip(raw,norm,res=res); norms.append(norm)
    inorm=outnorm=ctanorm=None
    for k,did in [("intro",os.getenv("INTRO_DRIVE_ID","")),("outro",os.getenv("OUTRO_DRIVE_ID","")),("cta",os.getenv("CTA_DRIVE_ID",""))]:
        if did and download_latest(did, f"{k}.mp4"):
            n=normalize_clip(f"{k}.mp4",f"norm_{k}.mp4",res=res)
            if k=="intro": inorm=n
            elif k=="outro": outnorm=n
            else: ctanorm=n
    if not inorm: render_fallback_clip("intro",3,"fb_i.mp4",meta=first_meta,res=res); inorm=normalize_clip("fb_i.mp4","norm_intro.mp4",res=res)
    if not outnorm: render_fallback_clip("outro",2,"fb_o.mp4",res=res); outnorm=normalize_clip("fb_o.mp4","norm_outro.mp4",res=res)
    if not ctanorm: render_fallback_clip("cta",5,"fb_c.mp4",res=res); ctanorm=normalize_clip("fb_c.mp4","norm_cta.mp4",res=res)
    order=[inorm]+norms+[outnorm,ctanorm]
    with open("concat.txt","w") as f:
        for p in order: f.write(f"file '{p}'\n")
    final="final.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","concat.txt","-c","copy",final], check=False)
    fid=upload_to_gdrive(final,gdf,name=f"{name}_{serial['episode']}.mp4")
    send_telegram_message(f"✅ {name} {serial['label']} Drive: {fid}")
if __name__=="__main__": main()

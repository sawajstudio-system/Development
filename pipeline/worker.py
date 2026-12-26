import os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core.asset_sync import sync_assets
from core.gdrive_upload import upload_to_gdrive
from core.notify_telegram import send_telegram_message
from pipeline.scene_renderer import render_fallback_clip, normalize_clip
def main():
    sync_assets()
    dur=float(os.getenv("DURATION","3")); text=os.getenv("SEGMENT_TEXT","SAWAJ STUDIO")
    res=os.getenv("RESOLUTION","1080:1920"); gdf=os.getenv("GDRIVE_FOLDER_ID","")
    kind=os.getenv("SEGMENT_KIND","segment"); out=f"{kind}.mp4"
    render_fallback_clip(kind,dur,out,text=text,res=res)
    norm=normalize_clip(out,f"norm_{kind}.mp4",res=res)
    fid=upload_to_gdrive(norm,gdf,name=f"{kind}.mp4")
    send_telegram_message(f"✅ {kind} Drive: {fid}")
if __name__=="__main__": main()

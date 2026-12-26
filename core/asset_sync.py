import pathlib, shutil, subprocess
def sync_assets():
    lf=pathlib.Path("fonts_local"); lf.mkdir(exist_ok=True)
    sf=pathlib.Path.home()/".local"/"share"/"fonts"; sf.mkdir(parents=True, exist_ok=True)
    for base in [pathlib.Path("../Factory_asset"), pathlib.Path("Factory_asset")]:
        if base.exists():
            for f in base.rglob("*.ttf"):
                try: shutil.copy2(f, lf/f.name); shutil.copy2(f, sf/f.name)
                except Exception: pass
    subprocess.run(["fc-cache","-f"], check=False)
    return None

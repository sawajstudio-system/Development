import json, pathlib
def get_next_serial():
    p = pathlib.Path("state/global_counter.json"); p.parent.mkdir(parents=True, exist_ok=True)
    d={"serial":0}
    if p.exists():
        try: d=json.loads(p.read_text(encoding="utf-8"))
        except Exception: pass
    n=int(d.get("serial",0))+1; d["serial"]=n
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")
    season=f"S{((n-1)//50)+1:02d}"; ep=f"EP-{n:04d}"
    return {"serial":n,"episode":ep,"season":season,"label":f"{season} · {ep}"}

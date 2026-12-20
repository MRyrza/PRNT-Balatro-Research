import os,sys,json,time
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["LOCALAPPDATA"],"bililive","User Data","25832578")
for fn in ["untitledv2.json", os.path.join("Scene Collection","support_group_collection.json")]:
    p=os.path.join(base,fn); s=open(p,encoding="utf-8").read()
    print(fn, "mtime", time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))), "len", len(s), "投影", s.count("投影"), "Balatro", s.lower().count("balatro"))
    j=json.loads(s)
    for src in j.get("sources",[]):
        if src.get("id")=="window_capture":
            print("  window_capture:", src.get("name"), {k:v for k,v in (src.get("settings") or {}).items() if k in ("window","capture_from_whole_screen","method","compatibility","client_area")})

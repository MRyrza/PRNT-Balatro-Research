import os,sys,json,time
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["LOCALAPPDATA"],"bililive","User Data","25832578")
for fn in ["untitledv2.json", os.path.join("Scene Collection","support_group_collection.json")]:
    p=os.path.join(base,fn); s=open(p,encoding="utf-8").read(); j=json.loads(s)
    print("FILE",fn,"mtime",time.strftime("%H:%M:%S",time.localtime(os.path.getmtime(p))))
    print(" current_scene", j.get("current_scene"))
    for key in ("Desktop Audio","Mic/Aux"):
        if key in j:
            v=j[key]; print(" top",key,"id",v.get("id"),"muted",v.get("muted"),"volume",v.get("volume"),"settings",v.get("settings"))
    for src in j.get("sources",[]):
        if src.get("id") not in ("scene",):
            print(" src",src.get("id"),repr(src.get("name")),"muted",src.get("muted"),"volume",src.get("volume"), str((src.get("settings") or {}))[:180])

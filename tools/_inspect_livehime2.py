import os,json,sys
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["LOCALAPPDATA"],"bililive","User Data","25832578")
for fn in ["untitledv2.json", os.path.join("Scene Collection","support_group_collection.json")]:
    p=os.path.join(base,fn)
    j=json.load(open(p,encoding="utf-8"))
    srcs=j.get("sources",[])
    print("FILE",fn,"sources",len(srcs))
    from collections import Counter
    print("kinds",Counter(s.get("id") for s in srcs))
    for s in srcs:
        if s.get("id") not in ("scene",): print(" ",s.get("id"),s.get("name"),list((s.get("settings") or {}).keys())[:8])

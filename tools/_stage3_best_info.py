import sys,torch,os,json
sys.stdout.reconfigure(encoding="utf-8")
for fn in ("best.pt","latest.pt"):
    p=rf"E:\model\PRNT\runs\stage3\{fn}"
    if os.path.exists(p):
        c=torch.load(p,map_location="cpu",weights_only=False)
        print(fn,{k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})
    else: print(fn,"missing",os.path.exists(p))
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\stage3\metrics.jsonl",encoding="utf-8") if l.strip()]
ev=[r for r in rows if r.get("eval_win_rate") is not None]
print("last update",rows[-1]["update"],"last step",rows[-1]["step"],"evals",len(ev),"best eval",max(r["eval_win_rate"] for r in ev))
print("best eval update",max(ev,key=lambda r:r["eval_win_rate"])["update"])

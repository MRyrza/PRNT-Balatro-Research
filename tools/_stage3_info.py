import sys,json,torch,os
sys.stdout.reconfigure(encoding="utf-8")
for fn in ("best.pt","latest.pt"):
    p=rf"E:\model\PRNT\runs\stage3\{fn}"
    c=torch.load(p,map_location="cpu",weights_only=False)
    print(fn,{k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\stage3\metrics.jsonl",encoding="utf-8") if l.strip()]
print("updates",len(rows),"last",rows[-1]["update"],rows[-1]["step"])
ev=[r for r in rows if r.get("eval_win_rate") is not None]
print("evals",len(ev),"best",max(r["eval_win_rate"] for r in ev),"best update",max(ev,key=lambda r:r["eval_win_rate"])["update"],"last eval",ev[-1]["eval_win_rate"],ev[-1]["eval_mean_ante"])

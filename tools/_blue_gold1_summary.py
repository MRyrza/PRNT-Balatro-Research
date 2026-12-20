import torch,json,sys
sys.stdout.reconfigure(encoding="utf-8")
for fn in ("best.pt","latest.pt"):
    c=torch.load(rf"E:\model\PRNT\runs\blue_gold1\{fn}",map_location="cpu",weights_only=False)
    print(fn,{k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\blue_gold1\metrics.jsonl",encoding="utf-8") if l.strip()]
ev=[r for r in rows if r.get("eval_win_rate") is not None]
print("updates",len(rows),"first",rows[0]["update"],"last",rows[-1]["update"],rows[-1]["step"])
print("evals",len(ev),"best",max(r["eval_win_rate"] for r in ev),"at",max(ev,key=lambda r:r["eval_win_rate"])["update"],"last",ev[-1]["eval_win_rate"],ev[-1]["eval_mean_ante"])

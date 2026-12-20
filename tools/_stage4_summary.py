import json,sys,os,torch
sys.stdout.reconfigure(encoding="utf-8")
for fn in ["stage4-eval-matrix-final-latest-model.json","stage4-eval-matrix-final-best-ema.json"]:
    j=json.load(open(os.path.join(r"E:\model\runs",fn),encoding="utf-8")); w=j["decks_white"]; g=j["decks_gold"]
    def agg(xs):
        n=sum(x["n"] for x in xs); wins=sum(x["wins"] for x in xs); return wins,n,wins/n,sum(x["mean_ante"] for x in xs)/len(xs)
    print("===",fn,"step",j.get("global_step"))
    print(" white",agg(w)," gold",agg(g))
    print(" white top:",", ".join(f"{x['name']} {x['win_rate']*100:.0f}%" for x in sorted(w,key=lambda z:-z['win_rate'])[:8]))
    print(" gold sorted:",", ".join(f"{x['name']} {x['win_rate']*100:.1f}%" for x in sorted(g,key=lambda z:-z['win_rate'])))
for fn in ("best.pt","latest.pt"):
    c=torch.load(rf"E:\model\PRNT\runs\stage4\{fn}",map_location="cpu",weights_only=False)
    print(fn,{k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\stage4\metrics.jsonl",encoding="utf-8") if l.strip()]
ev=[r for r in rows if r.get("eval_win_rate") is not None]
print("updates",len(rows),"last",rows[-1]["update"],rows[-1]["step"],"evals",len(ev),"best_dev",max(r["eval_win_rate"] for r in ev),"at update",max(ev,key=lambda r:r["eval_win_rate"])["update"])
print("last eval",ev[-1]["eval_win_rate"],ev[-1]["eval_mean_ante"])

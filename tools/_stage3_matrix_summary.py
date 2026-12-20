import json,sys,os
sys.stdout.reconfigure(encoding="utf-8")
for fn in ["stage3-eval-matrix-final-latest-model.json","stage3-eval-matrix-final-best-ema.json"]:
    j=json.load(open(os.path.join(r"E:\model\runs",fn),encoding="utf-8")); w=j["decks_white"]; g=j["decks_gold"]
    def agg(xs):
        n=sum(x["n"] for x in xs); wins=sum(x["wins"] for x in xs); return wins,n,wins/n if n else None, sum(x["mean_ante"] for x in xs)/len(xs)
    print("===",fn,"step",j.get("global_step"))
    print(" white",agg(w)," gold",agg(g))
    print(" white sorted:",", ".join(f"{x['name']} {x['win_rate']*100:.0f}%" for x in sorted(w,key=lambda z:-z['win_rate'])))
    print(" gold sorted:",", ".join(f"{x['name']} {x['win_rate']*100:.1f}%" for x in sorted(g,key=lambda z:-z['win_rate'])))
    print(" gold mean-ante top:",", ".join(f"{x['name']} {x['mean_ante']:.2f}" for x in sorted(g,key=lambda z:-z['mean_ante'])[:5]))

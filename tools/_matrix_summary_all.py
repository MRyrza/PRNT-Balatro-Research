import json,sys,os
sys.stdout.reconfigure(encoding="utf-8")
for fn in ["stage1-eval-matrix-final-latest-model.json","stage2-eval-matrix-final-latest-model.json","stage2-eval-matrix-final-best-ema.json"]:
    p=os.path.join(r"E:\model\runs",fn)
    j=json.load(open(p,encoding="utf-8")); w=j["decks_white"]; g=j["decks_gold"]
    def agg(xs):
        n=sum(x["n"] for x in xs); wins=sum(x["wins"] for x in xs); return wins,n,wins/n if n else None, sum(x["mean_ante"] for x in xs)/len(xs)
    print("===",fn,"step",j.get("global_step"))
    print(" white",agg(w)," gold",agg(g))
    print(" white deck: "+", ".join(f"{x['name']} {x['win_rate']*100:.0f}%" for x in w))
    print(" gold deck: "+", ".join(f"{x['name']} {x['win_rate']*100:.1f}%" for x in g))
    print(" gold best means", sorted([(x["mean_ante"],x["name"]) for x in g], reverse=True)[:4])

import json,sys
sys.stdout.reconfigure(encoding="utf-8")
for fn in ("stage4-eval-matrix-final-latest-model.json","stage4-eval-matrix-final-best-ema.json"):
    j=json.load(open(r"E:\model\runs"+"\\"+fn,encoding="utf-8"))
    print("===",fn)
    print(" white:",", ".join(f"{x['name']} {x['win_rate']*100:.0f}%" for x in sorted(j["decks_white"],key=lambda z:(-z['win_rate'],-z['mean_ante']))))
    print(" gold:",", ".join(f"{x['name']} {x['win_rate']*100:.1f}%" for x in sorted(j["decks_gold"],key=lambda z:(-z['win_rate'],-z['mean_ante']))))

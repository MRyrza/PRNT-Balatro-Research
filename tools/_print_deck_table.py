import json,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage3-eval-matrix-final-latest-model.json",encoding="utf-8"))
w={x["name"]:x for x in j["decks_white"]}; g={x["name"]:x for x in j["decks_gold"]}
print("| 牌组 | 白注 (n=100) | 金注 (n=200) | 金注平均最高底注 |")
print("|---|---:|---:|---:|")
for n,x in sorted(g.items(), key=lambda kv:(-kv[1]["win_rate"],-kv[1]["mean_ante"])):
    ww=w[n]
    print(f"| {n} | {ww['wins']}/{ww['n']} = {ww['win_rate']*100:.0f}% | {x['wins']}/{x['n']} = {x['win_rate']*100:.1f}% | {x['mean_ante']:.2f} |")
print("white mean %.4f gold mean %.4f"%(sum(x["win_rate"] for x in j["decks_white"])/15, sum(x["win_rate"] for x in j["decks_gold"])/15))

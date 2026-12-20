import json,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage3-eval-matrix-final-latest-model.json",encoding="utf-8"))
g=j["decks_gold"]
order=sorted(g,key=lambda x:(-x["win_rate"],-x["mean_ante"],-x["wins"]))
for i,x in enumerate(order,1): print(i,x["back"],x["name"],f"{x['win_rate']*100:.1f}%",x["mean_ante"])

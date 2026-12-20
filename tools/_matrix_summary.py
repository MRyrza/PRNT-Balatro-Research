import json,sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\model\runs\stage1-eval-matrix-final-latest-model.json"
j=json.load(open(p,encoding="utf-8"))
w=j["decks_white"]; g=j["decks_gold"]
print("white mean", sum(x["win_rate"] for x in w)/len(w), "wins",sum(x["wins"] for x in w),"n",sum(x["n"] for x in w),"gold mean", sum(x["win_rate"] for x in g)/len(g), "wins", sum(x["wins"] for x in g),"n",sum(x["n"] for x in g))
for x in w: print("W",x["name"],x["wins"],x["n"],round(x["win_rate"]*100,1))
for x in g: print("G",x["name"],x["wins"],x["n"],round(x["win_rate"]*100,1))

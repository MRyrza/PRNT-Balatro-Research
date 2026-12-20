import json,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage3-eval-matrix-final-latest-model.json",encoding="utf-8"))
g=j["decks_gold"]
x=g[0]
print("keys",list(x.keys()))
print("first",x)

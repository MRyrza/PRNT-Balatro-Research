import json
j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8")); out=j["outcomes"]
idx=list(range(0,500,5))[:20]
print("expected wins",sum(out[i] for i in idx),"/",len(idx))

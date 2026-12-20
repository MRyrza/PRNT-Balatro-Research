import json
j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8")); out=j["outcomes"]
for step in (10,5,4,3):
    idx=list(range(0,500,step)); print(step,len(idx),sum(out[i] for i in idx), "%.1f%%"%(100*sum(out[i] for i in idx)/len(idx)))

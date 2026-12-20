import json,sys,random
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8"))
out=j["outcomes"]; seeds=j["seeds"]
for n in (20,50,100,150,200,250,500): print(n,sum(out[:n]),"%.1f%%"%(100*sum(out[:n])/n))
# every 5th among 500 =100
idx=list(range(0,500,5)); print("every5_100",sum(out[i] for i in idx),"%.0f%%"%(sum(out[i] for i in idx)))
# deterministically shuffled 100 using random seed
idx=list(range(500)); random.Random(20261220).shuffle(idx); idx=idx[:100]; print("shuffled100",sum(out[i] for i in idx),"%.0f%%"%(sum(out[i] for i in idx)),[seeds[i] for i in idx[:3]])

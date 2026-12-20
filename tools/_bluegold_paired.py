import json,sys
sys.stdout.reconfigure(encoding="utf-8")
def load(name):
    j=json.load(open(rf"E:\model\runs\bluegold-eval500-{name}.json",encoding="utf-8")); return j
for k in ["stage4best_ema","bluegold1_best_ema","bluegold1_latest_ema","bluegold1_latest_raw"]:
    j=load(k); print(k, list(j.keys())[:15]);
    break
a=load("stage4best_ema")["outcomes"]; b=load("bluegold1_latest_ema")["outcomes"]
print("both",sum(1 for x,y in zip(a,b) if x and y),"only_s4",sum(1 for x,y in zip(a,b) if x and not y),"only_ft",sum(1 for x,y in zip(a,b) if y and not x),"neither",sum(1 for x,y in zip(a,b) if not x and not y))
# McNemar exact-ish binomial two-sided
from math import comb
n=sum(1 for x,y in zip(a,b) if x!=y); k=sum(1 for x,y in zip(a,b) if y and not x)
if n:
    p=sum(comb(n,i) for i in range(0,min(k,n-k)+1))*2/2**n
    print("discordant",n,"ft_only",k,"two-sided binomial p approx",min(1.0,p))

import json,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8"))
print("keys",list(j.keys()))
print("wins",j.get("wins"),"n",j.get("n"),"outcomes type",type(j.get("outcomes")), "len",len(j.get("outcomes",[])))
if "outcomes" in j: print("first50 wins",sum(j["outcomes"][:50]),"first20",sum(j["outcomes"][:20]))
if "seeds" in j: print("first3 seeds",j["seeds"][:3])

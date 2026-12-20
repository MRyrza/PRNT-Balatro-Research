import json,sys
sys.stdout.reconfigure(encoding="utf-8")
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\stage4\metrics.jsonl",encoding="utf-8") if l.strip()]
r=rows[-1]; print("keys",list(r.keys()))
for k in r:
    if any(s in k.lower() for s in ("lr","plateau","best","eval","step","update")): print(k,r[k])
# show any LR PLATEAU occurrences

import json,random,re,glob,sys,os
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json",encoding="utf-8"))
seeds=list(dict.fromkeys(j["seeds"]))
files=glob.glob(r"E:\model\logs\live-*.log")
used=set()
for f in files:
    try:
        t=open(f,encoding="utf-8",errors="replace").read()
        used |= set(re.findall(r"seed=([A-Z0-9]{8})",t))
    except Exception as e: print("read err",f,e)
# explicitly include seeds observed in session UI / previous queue
used |= set("8HLL3P7F FGP4M4O6 T671EEEE IE456DS9 B6VA2LU8 F9C91Y81 Q3ZTMFVT PSGLKRP6 QB8AV6KR 66EA6U43 ULELDIWS XYM1DI7X".split())
rng=random.Random(20261219)
rng.shuffle(seeds)
new=[s for s in seeds if s not in used][:4]
print("LOG_FILES",len(files),"USED_COUNT",len(used))
print("USED:",",".join(sorted(used)))
print("NEW_SEEDS:",",".join(new))
open(r"E:\model\runs\live-seed-queue.txt","w",encoding="utf-8").write("\n".join(new)+"\n")

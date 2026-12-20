import json,random,re,glob,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json",encoding="utf-8"))
seeds=list(dict.fromkeys(j["seeds"]))
used=set()
for f in glob.glob(r"E:\model\logs\live-*.log"):
    try: used |= set(re.findall(r"seed=([A-Z0-9]{8})", open(f,encoding="utf-8",errors="replace").read()))
    except Exception: pass
for f in glob.glob(r"E:\model\runs\live-seed-queue*.txt"):
    try: used |= set(re.findall(r"[A-Z0-9]{8}", open(f,encoding="utf-8").read()))
    except Exception: pass
rng=random.Random(20261222); rng.shuffle(seeds)
new=[s for s in seeds if s not in used][:4]
print("USED",len(used)); print("NEW_BLUE_SEEDS:",",".join(new))
open(r"E:\model\runs\live-seed-queue-gold3-blue.txt","w",encoding="utf-8").write("\n".join(new)+"\n")
open(r"E:\model\runs\live-seed-queue.txt","w",encoding="utf-8").write("\n".join(new)+"\n")

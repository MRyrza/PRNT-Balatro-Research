import sys,zlib,os,re,json
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
p=os.path.join(os.environ["APPDATA"],"Balatro","1","meta.jkr")
s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
m=re.search(r'\["unlocked"\]=\{(.*?)\},',s,re.S)
ids=set(re.findall(r'\["([^"]+)"\]=true',m.group(1)))
c=json.load(open(r"E:\model\PRNT\.venv\Lib\site-packages\jackdaw\engine\data\centers.json",encoding="utf-8"))
print("unlocked",len(ids),"centers",len(c))
miss=[k for k in c if k not in ids]
g=defaultdict(list)
for k in miss: g[c[k].get("set")].append(k)
for setname,ks in g.items(): print(setname,len(ks),ks[:40])
print("centers sets", sorted(set(v.get("set") for v in c.values())))
print("j_onyx unlocked?", "j_onyx_agate" in ids, "j_wee?", "j_wee" in ids)

import sys,zlib,os,re,json
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
c=json.load(open(r"E:\model\PRNT\.venv\Lib\site-packages\jackdaw\engine\data\centers.json",encoding="utf-8"))
s=zlib.decompress(open(os.path.join(os.environ["APPDATA"],"Balatro","1","meta.jkr"),"rb").read(),-15).decode("utf-8","replace")
pos=s.index('["unlocked"]={')+len('["unlocked"]={'); depth=1; i=pos
while depth>0 and i<len(s):
    if s[i]=='{': depth+=1
    elif s[i]=='}': depth-=1
    i+=1
seg=s[pos:i-1]
ids=set(re.findall(r'\["([^"]+)"\]=true',seg))
g=defaultdict(list)
for k,v in c.items():
    if v.get("unlocked") is False and k not in ids: g[v.get("set")].append(k)
for st,ks in g.items(): print(st,len(ks),ks)
print("Total missing conditional",sum(len(v) for v in g.values()))

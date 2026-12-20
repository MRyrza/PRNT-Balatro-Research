import sys,json,zlib,os,re
sys.stdout.reconfigure(encoding="utf-8")
c=json.load(open(r"E:\model\PRNT\.venv\Lib\site-packages\jackdaw\engine\data\centers.json",encoding="utf-8"))
for k in ["j_onyx_agate","j_rocket","j_wee","j_obelisk","c_hermit","c_mercury"]:
    v=c[k]; print(k, "default_unlocked_field=",v.get("unlocked"),"unlock_condition=",v.get("unlock_condition"), "set=",v.get("set"))
# count centers where unlocked field is false and true
from collections import Counter
print(Counter(bool(v.get("unlocked")) for v in c.values()))
# decode meta unlocked map length properly using bracket matching
s=zlib.decompress(open(os.path.join(os.environ["APPDATA"],"Balatro","1","meta.jkr"),"rb").read(),-15).decode("utf-8","replace")
pos=s.index('["unlocked"]={')+len('["unlocked"]={'); depth=1; i=pos
while depth>0 and i<len(s):
    if s[i]=='{': depth+=1
    elif s[i]=='}': depth-=1
    i+=1
seg=s[pos:i-1]
ids=set(re.findall(r'\["([^"]+)"\]=true',seg))
print("meta unlocked len",len(seg),"count",len(ids))
print({k:(k in ids) for k in ["j_onyx_agate","j_rocket","j_wee","j_obelisk","c_hermit","c_mercury"]})
miss_j=[k for k,v in c.items() if v.get("set")=="Joker" and not v.get("unlocked") and k not in ids]
print("missing conditional jokers",len(miss_j),miss_j)

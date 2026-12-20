import sys,zlib,os,re,json,glob
sys.stdout.reconfigure(encoding="utf-8")
p=os.path.join(os.environ["APPDATA"],"Balatro","1","meta.jkr")
s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
m=re.search(r'\["unlocked"\]=\{(.*?)\},',s,re.S)
print("unlocked segment len", len(m.group(1)) if m else None)
ids=set(re.findall(r'\["([^"]+)"\]=true',m.group(1))) if m else set()
print("unlocked count", len(ids)); print("sample", sorted(ids)[:20])
# find centers.json
files=glob.glob(r"E:\model\PRNT\.venv\Lib\site-packages\jackdaw\**\centers.json",recursive=True)
print("centers files",files[:3])
if files:
    c=json.load(open(files[0],encoding="utf-8"))
    print("centers type",type(c), "len",len(c))
    if isinstance(c,dict):
        print("keys sample",list(c)[:10])
        # inspect shape
        k=next(iter(c)); v=c[k]; print("first",k, type(v), list(v)[:12] if isinstance(v,dict) else None)
    else:
        print("first",c[0])

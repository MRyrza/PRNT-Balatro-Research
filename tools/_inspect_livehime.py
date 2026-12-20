import os, json, sys
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["LOCALAPPDATA"],"bililive","User Data","25832578")
for root,dirs,files in os.walk(base):
    if any(x in root for x in ["Cache","Crash","Media"]): continue
    for f in files:
        p=os.path.join(root,f)
        if f.lower().endswith(('.json','.db','.log')) or 'Scene' in root:
            try: print(os.path.relpath(p,base), os.path.getsize(p))
            except: pass
print('--- untitledv2.json ---')
p=os.path.join(base,'untitledv2.json')
if os.path.exists(p):
    j=json.load(open(p,encoding='utf-8'))
    print('type',type(j), 'topkeys', list(j)[:30] if isinstance(j,dict) else len(j))
    s=json.dumps(j,ensure_ascii=False)
    print(s[:1200])
print('--- Scene Collection files ---')
sc=os.path.join(base,'Scene Collection')
if os.path.isdir(sc):
    print(os.listdir(sc))
    for f in os.listdir(sc)[:3]:
        fp=os.path.join(sc,f)
        if os.path.isfile(fp):
            try:
                s=open(fp,encoding='utf-8').read()
                print(f, len(s), s[:800].replace('\n',' '))
            except Exception as e: print(e)

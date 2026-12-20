import os,zlib,re,sys,time
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["APPDATA"],"Balatro")
for fn in ["settings.jkr"]:
    p=os.path.join(base,fn)
    try:
        s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
        i=s.find('["SOUND"]'); print("SOUND",s[i:i+100]);
        for kw in ["current_setup","profile"]:
            j=s.find('["'+kw+'"'); print(kw, s[j:j+80] if j>=0 else "not found")
    except Exception as e: print(fn,"ERR",e)
for d in sorted(x for x in os.listdir(base) if x.isdigit()):
    pp=os.path.join(base,d,"profile.jkr")
    if os.path.exists(pp):
        try:
            s=zlib.decompress(open(pp,"rb").read(),-15).decode("utf-8","replace")
            name=re.search(r'\["name"\]=("(?:[^"\\]|\\.)*")',s); print("profile dir",d,"name", name.group(1) if name else None, "len",len(s), "sample", s[:80]); print(" keys:", re.findall(r'\["(\w+)"\]=',s)[:25])
        except Exception as e: print(d,"ERR",e)
    mm=os.path.join(base,d,"meta.jkr")
    if os.path.exists(mm):
        try:
            s=zlib.decompress(open(mm,"rb").read(),-15).decode("utf-8","replace")
            pos=s.index('["unlocked"]={')+len('["unlocked"]={'); depth=1; i=pos
            while depth>0:
                if s[i]=='{': depth+=1
                elif s[i]=='}': depth-=1
                i+=1
            seg=s[pos:i-1]; ids=set(re.findall(r'\["([^"]+)"\]=true',seg)); print(" dir",d,"meta unlocked count",len(ids),"j_wee",("j_wee" in ids),"j_onyx",("j_onyx_agate" in ids),"v_illusion",("v_illusion" in ids))
        except Exception as e: print(d,"meta ERR",e)

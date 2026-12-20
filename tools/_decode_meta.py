import sys,zlib,os,re
sys.stdout.reconfigure(encoding="utf-8")
base=os.path.join(os.environ["APPDATA"],"Balatro","1")
for fn in ["meta.jkr","profile.jkr","settings.jkr"]:
    p=os.path.join(base,fn)
    if not os.path.exists(p):
        p=os.path.join(os.environ["APPDATA"],"Balatro",fn)
    try:
        s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
        print("FILE",fn,"len",len(s))
        for kw in ["unlock","Unlock","unlocked","discovered","j_onyx_agate","j_wee","j_rocket","j_obelisk"]:
            ms=[m.start() for m in re.finditer(kw,s)]
            if ms: print(" ",kw,len(ms),s[max(0,ms[0]-80):ms[0]+150].replace("\n"," "))
        if fn=="meta.jkr": print(" tail:",s[:1200])
    except Exception as e: print(fn,"ERR",e)

import sys,zlib,os,re
sys.stdout.reconfigure(encoding="utf-8")
paths=[os.path.join(os.environ["APPDATA"],"Balatro","1","profile.jkr"), r"E:\model\backups\20261219-152651\Balatro-AppData\1\profile.jkr"]
for p in paths:
    b=open(p,"rb").read(); print("FILE",p,"len",len(b))
    ok=False
    for w in idx if False else range(-15,16):
        try:
            d=zlib.decompress(b,w)
            print(" decompressed wbits",w,"len",len(d),"prefix",d[:80])
            s=d.decode("utf-8","replace"); print(" unlocked true count",s.count("unlocked=true"), "unlocked false count", s.count("unlocked=false")); print("snippet",s[:1000]); ok=True; break
        except Exception: pass
    if not ok:
        # maybe has a small header; try skipping bytes
        for off in range(0,32):
            try:
                d=zlib.decompress(b[off:],-15); print(" decompressed after skip",off,"len",len(d),"prefix",d[:80]); ok=True; break
            except Exception: pass
    if not ok: print(" not decodable directly")

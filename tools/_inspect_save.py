import sys,zlib,os
p=os.path.join(os.environ["APPDATA"],"Balatro","1","profile.jkr")
b=open(p,"rb").read()
for w in (15,31,47):
    try:
        d=zlib.decompress(b,w); print("zlib w",w,"len",len(d),d[:120]); break
    except Exception as e: print("fail",w,e)

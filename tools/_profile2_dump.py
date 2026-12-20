import os,zlib,sys
sys.stdout.reconfigure(encoding="utf-8")
for d in ["2"]:
    p=os.path.join(os.environ["APPDATA"],"Balatro",d,"profile.jkr")
    s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
    print(s[:3500])
    print("...TAIL...",s[-500:])

import os,zlib,re,sys
sys.stdout.reconfigure(encoding="utf-8")
for base in [os.path.join(os.environ["APPDATA"],"Balatro"), os.path.join(os.environ["APPDATA"],"Balatro","1")]:
    p=os.path.join(base,"settings.jkr")
    if os.path.exists(p):
        s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
        for m in re.finditer(r'[^,{}\[\]]*(?:volume|audio|sound|mute|music|sfx)[^,{}\[\]]*(?:=[^,{}]*)?', s, re.I):
            print(m.group(0)[:200])

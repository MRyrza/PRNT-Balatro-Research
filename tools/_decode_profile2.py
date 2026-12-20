import sys,zlib,os,re
sys.stdout.reconfigure(encoding="utf-8")
p=os.path.join(os.environ["APPDATA"],"Balatro","1","profile.jkr")
b=open(p,"rb").read(); s=zlib.decompress(b,-15).decode("utf-8","replace")
print("len",len(s))
for kw in ["unlock","Unlocked","discover","j_rocket","j_onyx_agate","j_wee","j_obelisk"]:
    idxs=[m.start() for m in re.finditer(kw,s,re.I)]
    print(kw,len(idxs))
    for i in idxs[:3]: print("  ",s[max(0,i-60):i+100].replace("\n"," "))
print("tail:",s[-1500:])

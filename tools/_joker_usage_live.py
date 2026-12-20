import glob,re,collections,os,sys
sys.stdout.reconfigure(encoding="utf-8")
def readlog(f):
    b=open(f,"rb").read()
    if b[:2]==b"\xff\xfe": return b.decode("utf-16",errors="replace")
    if b[:3]==b"\xef\xbb\xbf": return b.decode("utf-8-sig",errors="replace")
    return b.decode("utf-8",errors="replace")
def analyze(label,pat):
    files=glob.glob(pat)
    buys=collections.Counter(); games=collections.defaultdict(set); per=collections.defaultdict(collections.Counter)
    for f in files:
        t=readlog(f)
        for line in t.splitlines():
            m=re.search(r'\]\s+(BuyShop|PickPack)\S*\s+\(?(j_[a-z0-9_]+)\)?',line)
            if m and ('top3:' in line):
                # only the chosen action before '||'
                chosen=line.split('||')[0]
                m2=re.search(r'\]\s+(BuyShop|PickPack)\S*\s+\(?(j_[a-z0-9_]+)\)?',chosen)
                if m2:
                    key=m2.group(2); buys[key]+=1; games[key].add(os.path.basename(f)); per[key][m2.group(1)]+=1
    print("===",label,"files",len(files),"===")
    for name,c in buys.most_common(15): print(f"{name}: {c} (games {len(games[name])}; {dict(per[name])})")
    return buys
g=analyze("stage3 gold (Red EMA + Blue raw)",r"E:\model\logs\live-gold-*.log")
w=analyze("stage2 White",r"E:\model\logs\live-stage2-*.log")
print("=== sample j_ lines read ok ===")
t=readlog(r"E:\model\logs\live-gold-blue-FXWFTFNL.log"); print("len",len(t),"j_ lines",t.count("j_"))

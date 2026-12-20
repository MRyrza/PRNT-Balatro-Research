import re,os,sys,urllib.parse
sys.stdout.reconfigure(encoding="utf-8")
base=r"E:\model"
for fn in ["execution-report.md","daybreak-cr-research-report.md","balatro-training-livestream-roadmap.md"]:
    p=os.path.join(base,fn); s=open(p,encoding="utf-8").read()
    links=re.findall(r'\]\((\./[^)]+)\)',s)
    bad=[]
    for l in links:
        path=os.path.normpath(os.path.join(base,urllib.parse.unquote(l.split('#')[0])))
        if not os.path.exists(path): bad.append(l)
    print(fn,"links",len(links),"bad",len(bad)); [print("  BAD",b) for b in bad[:20]]

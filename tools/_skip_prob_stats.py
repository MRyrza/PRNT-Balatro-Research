import glob,re,sys
sys.stdout.reconfigure(encoding="utf-8")
def rd(f):
    b=open(f,"rb").read()
    return b.decode("utf-16",errors="replace") if b[:2]==b"\xff\xfe" else b.decode("utf-8-sig",errors="replace") if b[:3]==b"\xef\xbb\xbf" else b.decode("utf-8",errors="replace")
vals=[]; ex=[]; lines=0
for f in glob.glob(r"E:\model\logs\live-*.log"):
    for line in rd(f).splitlines():
        if 'top3:' in line and 'blind_select' in line:
            lines+=1
            probs=[float(x) for x in re.findall(r'SkipBlind ([\d.]+)%',line)]
            if probs:
                vals.append(max(probs)); ex.append((max(probs),f.split('\\')[-1],line.strip()[:200]))
print("blind_select lines",lines,"with SkipBlind in top3",len(vals))
for th in (0.1,1,5,10,25,50): print("max skip prob >=",th,"%:",sum(v>=th for v in vals))
if vals: print("max %.3f%%"%max(vals), "mean %.3f%%"%(sum(vals)/len(vals)))
for p,f,l in sorted(ex,reverse=True)[:6]: print(f"{p:.1f}%",f,l[:160])

import glob,re,sys,os
sys.stdout.reconfigure(encoding="utf-8")
def rd(f):
    b=open(f,"rb").read()
    if b[:2]==b"\xff\xfe": return b.decode("utf-16",errors="replace")
    if b[:3]==b"\xef\xbb\xbf": return b.decode("utf-8-sig",errors="replace")
    return b.decode("utf-8",errors="replace")
for label,pat in [("stage3 gold",r"E:\model\logs\live-gold-*.log"),("stage2 white",r"E:\model\logs\live-stage2-*.log"),("all live",r"E:\model\logs\live-*.log")]:
    files=glob.glob(pat); sel=skip=0; skip_lines=[]; blind_sel_lines=0
    for f in files:
        for line in rd(f).splitlines():
            if "] SelectBlind" in line: sel+=1
            if "] SkipBlind" in line:
                skip+=1
                if len(skip_lines)<8: skip_lines.append((os.path.basename(f),line.strip()[:200]))
    print(f"{label}: files={len(files)} SelectBlind={sel} SkipBlind={skip}")
    for a,b in skip_lines: print("  ",a,b)
# check top3 mentions of SkipBlind even if not chosen
for label,pat in [("stage3 gold",r"E:\model\logs\live-gold-*.log"),("stage2 white",r"E:\model\logs\live-stage2-*.log")]:
    files=glob.glob(pat); top=0; total=0; examples=[]
    for f in files:
        for line in rd(f).splitlines():
            if 'top3:' in line and 'blind_select' in line:
                total+=1
                if 'SkipBlind' in line.split('top3:')[1]:
                    top+=1
                    if len(examples)<5: examples.append((os.path.basename(f),line.strip()[:230]))
    print(f"{label}: blind_select decision lines={total}; top3 mentions SkipBlind={top}")
    for a,b in examples: print("  ",a,b)

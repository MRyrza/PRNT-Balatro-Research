import glob,re,sys,os
sys.stdout.reconfigure(encoding="utf-8")
def rd(f):
    b=open(f,"rb").read()
    return b.decode("utf-16",errors="replace") if b[:2]==b"\xff\xfe" else b.decode("utf-8-sig",errors="replace")
for f in sorted(glob.glob(r"E:\model\logs\live-gold-*.log")):
    t=rd(f).splitlines()
    end=next((l for l in t if l.startswith("=== GAME OVER") or l.startswith("=== WIN")),None)
    if not end: continue
    # last state line before end
    states=[l for l in t if l.startswith("[move ")]
    last=states[-1] if states else ""
    m=re.search(r'\[move (\d+) \| A(\d+) R(\d+) \|',last)
    mt=re.search(r'\| \$(-?\d+) \| ([\d,]+)/([\d,]+) \|',last)
    print(os.path.basename(f), "|", end.strip()[:130], "| last:", (m.group(0) if m else "?"), (mt.groups() if mt else "?"))

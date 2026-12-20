import glob,re,sys,os,statistics
sys.stdout.reconfigure(encoding="utf-8")
def rd(f):
    b=open(f,"rb").read()
    return b.decode("utf-16",errors="replace") if b[:2]==b"\xff\xfe" else b.decode("utf-8-sig",errors="replace")
rows=[]
for f in sorted(glob.glob(r"E:\model\logs\live-gold-*.log")):
    base=os.path.basename(f)
    if base in ("live-gold-batch1.log","live-gold-batch2.log","live-gold-blue-batch1.log"): continue
    lines=rd(f).splitlines()
    end=next((l for l in lines if l.startswith("=== GAME OVER") or l.startswith("=== WIN")),None)
    if not end: continue
    win = "=== WIN" in end
    m=re.search(r'=== (?:GAME OVER|WIN)!? \| seed=([A-Z0-9]+) \| Ante (\d+) Round (\d+) \| Chips ([\d,]+)',end)
    if not m: continue
    seed=m.group(1); ga=int(m.group(2)); gr=int(m.group(3)); final=int(m.group(4).replace(",",""))
    states=[l for l in lines if l.startswith("[move ")]
    last=states[-1] if states else ""
    mt=re.search(r'\| \$(-?\d+) \| ([\d,]+)/([\d,]+) \|',last)
    ms=re.search(r'\[move (\d+) \| A(\d+) R(\d+) \|',last)
    money=int(mt.group(1)) if mt else None; chips_b=int(mt.group(2).replace(",","")) if mt else None; target=int(mt.group(3).replace(",","")) if mt else None
    sa=int(ms.group(2)) if ms else ga; sr=int(ms.group(3)) if ms else gr
    short=(target-final) if target else None
    pct=(short/target*100) if target else None
    rows.append(dict(seed=seed,ante=sa,round=sr,boss=(sr%3==0),final=final,target=target,short=short,pct=pct,money=money,win=win,file=base))
print("games",len(rows),"wins",sum(r["win"] for r in rows))
print("boss losses",sum(1 for r in rows if (not r["win"]) and r["boss"]),"/",sum(not r["win"] for r in rows))
print("within 15% of target (losses):",sum(1 for r in rows if (not r["win"]) and r["pct"] is not None and r["pct"]<=15))
print("within 5% of target (losses):",sum(1 for r in rows if (not r["win"]) and r["pct"] is not None and r["pct"]<=5))
print("ago counts:", {a:sum(1 for r in rows if r["ante"]==a) for a in sorted({r["ante"] for r in rows})})
print("round counts:", {r:sum(1 for x in rows if x["round"]==r) for r in sorted({r["round"] for r in rows})})
print("negative final money:",sum(1 for r in rows if r["money"] is not None and r["money"]<0), [ (r["seed"],r["money"]) for r in rows if r["money"] is not None and r["money"]<0])
print("| seed | ante | round | boss | final chips | target | shortfall | % short | final money |")
for r in sorted(rows,key=lambda x:(x["ante"],x["round"],x["seed"])):
    print(f"| {r['seed']} | {r['ante']} | {r['round']} | {'是' if r['boss'] else '否'} | {r['final']:,} | {r['target']:,} | {r['short']:,} | {r['pct']:.1f}% | {r['money']} |")

import re,sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\model\logs\live-gold-blue-FXWFTFNL.log"
t=open(p,encoding="utf-8",errors="replace").read().splitlines()
jl=[l for l in t if "j_" in l]
print("count",len(jl))
for l in jl[:25]: print(l[:250])

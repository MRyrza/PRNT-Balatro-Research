import glob,sys
sys.stdout.reconfigure(encoding="utf-8")
for seed in ("9RKJCD3J","FXWFTFNL","WDWMMLY8"):
    p=glob.glob(rf"E:\model\logs\live-gold-*{seed}.log")[0]
    b=open(p,"rb").read(); t=b.decode("utf-16",errors="replace") if b[:2]==b"\xff\xfe" else b.decode("utf-8-sig",errors="replace")
    print(seed,"credit_card",t.count("j_credit_card"),"to_the_moon",t.count("j_to_the_moon"),"lines",len(t.splitlines()))

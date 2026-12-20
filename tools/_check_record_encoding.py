import json,sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\model\stream\live_record.json"
b=open(p,"rb").read(); print("first8",b[:8])
try:
    print(json.loads(b.decode("utf-8")))
except Exception as e: print("utf8 ERR",repr(e))
try:
    print("utf8-sig ok",json.loads(b.decode("utf-8-sig")))
except Exception as e: print("utf8sig ERR",repr(e))

import sys,time,json
sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs
o=Obs()
inp=o.request("GetInputList")["inputs"]
bs=[x for x in inp if x.get("inputKind")=="browser_source"]
print("browser inputs:",[(x["inputName"],x.get("inputKind")) for x in bs])
for b in bs:
    s=o.request("GetInputSettings",{"inputName":b["inputName"]})["inputSettings"]
    print("old url:",s.get("url"))
    s["url"]="http://127.0.0.1:8771/overlay.html?v=4"
    o.request("SetInputSettings",{"inputName":b["inputName"],"inputSettings":s})
time.sleep(3)
o.close()
print("set v=4")

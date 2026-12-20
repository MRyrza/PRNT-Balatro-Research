import json,sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\model\stream\live_record.json"
j=json.load(open(p,encoding="utf-8-sig"))
print("record:",j["label"],j["wins"],"W",j["losses"],"L",j["loss_streak"],"lossstreak",j["note"])

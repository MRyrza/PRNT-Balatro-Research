import json
import sys

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
pl = o.request("GetProfileList")
print("PROFILES current=", pl.get("currentProfileName"), "list=", pl.get("profiles"))
if "BalatroAI" not in pl.get("profiles", []):
    print("creating profile:", o.request("CreateProfile", {"profileName": "BalatroAI"}))
sl = o.request("GetSceneCollectionList")
print("SCENES current=", sl.get("currentSceneCollectionName"), "list=", sl.get("sceneCollections"))
if "BalatroAI" not in sl.get("sceneCollections", []):
    print("creating collection:", o.request("CreateSceneCollection", {"sceneCollectionName": "BalatroAI"}))
pl = o.request("GetProfileList")
sl = o.request("GetSceneCollectionList")
print("NOW profile=", pl.get("currentProfileName"), "collection=", sl.get("currentSceneCollectionName"))
print("scene list:", json.dumps(o.request("GetSceneList"), ensure_ascii=False)[:800])
print("video:", o.request("GetVideoSettings"))
print("stats:", o.request("GetStats"))
o.close()

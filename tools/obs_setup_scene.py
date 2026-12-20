import json
import sys
import time

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs, ObsError

o = Obs()
sl = o.request("GetSceneList")
scene = sl["currentProgramSceneName"]
print("current scene:", scene)
if scene == "场景":
    o.request("SetSceneName", {"sceneName": scene, "newSceneName": "Balatro AI 直播"})
    scene = "Balatro AI 直播"
    print("renamed scene ->", scene)


def ensure_input(name, kind, settings):
    inputs = [i["inputName"] for i in o.request("GetInputList").get("inputs", [])]
    if name in inputs:
        print("input exists:", name)
        return False
    resp = o.request("CreateInput", {"sceneName": scene, "inputName": name, "inputKind": kind, "inputSettings": settings, "sceneItemEnabled": True})
    print("created input:", name, resp)
    return True


ensure_input("Balatro 官方画面", "window_capture", {})
try:
    props = o.request("GetInputPropertiesListPropertyItems", {"inputName": "Balatro 官方画面", "propertyName": "window"})
    items = props.get("propertyItems", [])
    print("window property items:", len(items))
    for i in items:
        blob = (str(i.get("itemName", "")) + " " + str(i.get("itemValue", "")))
        if "balatro" in blob.lower():
            print("  candidate:", json.dumps(i, ensure_ascii=False))
    matches = [i for i in items if "balatro" in (str(i.get("itemName", "")) + " " + str(i.get("itemValue", ""))).lower()]
    if matches:
        chosen = matches[0]["itemValue"]
        print("chosen window value:", chosen)
        o.request("SetInputSettings", {"inputName": "Balatro 官方画面", "inputSettings": {"window": chosen, "capture_cursor": False}, "overlay": True})
        print("updated window capture settings:", o.request("GetInputSettings", {"inputName": "Balatro 官方画面"}))
    else:
        print("No Balatro window property item found")
except Exception as e:
    print("window property query failed:", repr(e))

ensure_input("AI 直播角标", "browser_source", {
    "url": "http://127.0.0.1:8771/overlay.html",
    "width": 1920,
    "height": 1080,
    "css": "body { background-color: rgba(0, 0, 0, 0); margin: 0; }",
    "fps": 30,
    "restart_when_active": False,
    "shutdown": False,
})
try:
    print("browser settings:", o.request("GetInputSettings", {"inputName": "AI 直播角标"}))
except Exception as e:
    print("browser settings query failed:", repr(e))

items = o.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
print("scene items:", json.dumps([{k: it.get(k) for k in ("sceneItemId", "sourceName", "inputKind", "sceneItemIndex", "sceneItemEnabled")} for it in items], ensure_ascii=False))
for it in items:
    sid = it["sceneItemId"]
    try:
        o.request("SetSceneItemTransform", {
            "sceneName": scene,
            "sceneItemId": sid,
            "sceneItemTransform": {
                "positionX": 0.0, "positionY": 0.0, "rotation": 0.0,
                "scaleX": 1.0, "scaleY": 1.0,
                "alignment": 5,
                "boundsType": "OBS_BOUNDS_STRETCH",
                "boundsAlignment": 0,
                "boundsWidth": 1920.0, "boundsHeight": 1080.0,
            },
        })
        print("transform set for", it["sourceName"])
    except Exception as e:
        print("transform failed for", it.get("sourceName"), repr(e))

# Give the browser source a moment to load the page and the capture source time to attach.
time.sleep(3)
for source_name, out_file in [("Balatro 官方画面", r"E:\model\stream\obs-preview-game.png"),
                              ("AI 直播角标", r"E:\model\stream\obs-preview-overlay.png")]:
    try:
        o.request("SaveSourceScreenshot", {"sourceName": source_name, "imageFormat": "png", "imageFilePath": out_file})
        print("saved screenshot:", out_file)
    except Exception as e:
        print("screenshot failed for", source_name, repr(e))

print("final scene list:", json.dumps(o.request("GetSceneList"), ensure_ascii=False)[:600])
print("video:", o.request("GetVideoSettings"))
o.close()

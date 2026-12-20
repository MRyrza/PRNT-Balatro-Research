import sys
import time

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
settings = o.request("GetInputSettings", {"inputName": "AI 直播角标"})["inputSettings"]
settings["url"] = "http://127.0.0.1:8771/overlay.html?v=2"
o.request("SetInputSettings", {"inputName": "AI 直播角标", "inputSettings": settings})
time.sleep(3)
o.request("SaveSourceScreenshot", {
    "sourceName": "Balatro AI 直播",
    "imageFormat": "png",
    "imageFilePath": r"E:\model\stream\obs-preview-scene.png",
})
print("overlay refreshed and scene screenshot saved")
o.close()

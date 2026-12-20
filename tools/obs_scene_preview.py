import sys

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
try:
    print(o.request("SaveSourceScreenshot", {
        "sourceName": "Balatro AI 直播",
        "imageFormat": "png",
        "imageFilePath": r"E:\model\stream\obs-preview-scene.png",
    }))
except Exception as e:
    print("SaveSourceScreenshot(scene) failed:", repr(e))
    # Fallback: capture via a short recording in the isolated BalatroAI profile.
    print("record status:", o.request("GetRecordStatus"))
o.close()

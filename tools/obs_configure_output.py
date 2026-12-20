import sys
import time

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
print("before video:", o.request("GetVideoSettings"))
print("set video:", o.request("SetVideoSettings", {
    "baseWidth": 1920, "baseHeight": 1080,
    "outputWidth": 1920, "outputHeight": 1080,
    "fpsNumerator": 30, "fpsDenominator": 1,
}))
for cat, name, val in [
    ("Output", "Mode", "Simple"),
    ("SimpleOutput", "StreamEncoder", "x264"),
    ("SimpleOutput", "VBitrate", "6000"),
    ("SimpleOutput", "ABitrate", "160"),
    ("SimpleOutput", "Preset", "veryfast"),
]:
    resp = o.request("SetProfileParameter", {"parameterCategory": cat, "parameterName": name, "parameterValue": val})
    print("set", cat, name, "=", val, resp)
print("record dir set:", o.request("SetRecordDirectory", {"recordDirectory": r"E:\model\stream\recordings"}))
print("after video:", o.request("GetVideoSettings"))
for cat, name in [("SimpleOutput", "StreamEncoder"), ("SimpleOutput", "VBitrate"), ("SimpleOutput", "Preset")]:
    r = o.request("GetProfileParameter", {"parameterCategory": cat, "parameterName": name})
    print("check", cat, name, "=", r.get("parameterValue"))
o.close()

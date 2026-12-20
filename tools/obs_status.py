import json
import sys

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
print("profile:", o.request("GetProfileList").get("currentProfileName"))
print("collection:", o.request("GetSceneCollectionList").get("currentSceneCollectionName"))
print("video:", o.request("GetVideoSettings"))
print("record dir:", o.request("GetRecordDirectory"))
for cat, name in [("Output", "Mode"), ("SimpleOutput", "StreamEncoder"), ("SimpleOutput", "VBitrate"),
                  ("SimpleOutput", "ABitrate"), ("SimpleOutput", "Preset"), ("SimpleOutput", "UseAdvanced"),
                  ("AdvOut", "Encoder"), ("AdvOut", "VBitrate"), ("AdvOut", "TrackIndex")]:
    try:
        r = o.request("GetProfileParameter", {"parameterCategory": cat, "parameterName": name})
        print(f"{cat}/{name}: value={r.get('parameterValue')!r} default={r.get('defaultParameterValue')!r}")
    except Exception as e:
        print(f"{cat}/{name}: ERR {e!r}")
try:
    s = o.request("GetStreamServiceSettings")
    st = s.get("streamServiceSettings", {})
    print("stream service type:", s.get("streamServiceType"))
    print("stream service setting keys/values (masked):", {k: ("<set>" if ("key" in k.lower() or "token" in k.lower() or "password" in k.lower()) and v else v) for k, v in st.items()})
except Exception as e:
    print("stream service query ERR:", repr(e))
print("stream status:", {k: v for k, v in o.request("GetStreamStatus").items() if k in ("outputActive", "outputReconnecting", "outputTimecode", "outputDuration", "outputCongestion", "outputSkippedFrames", "outputTotalFrames")})
print("record status:", {k: v for k, v in o.request("GetRecordStatus").items() if k in ("outputActive", "outputPaused", "outputTimecode", "outputDuration", "outputBytes")})
o.close()

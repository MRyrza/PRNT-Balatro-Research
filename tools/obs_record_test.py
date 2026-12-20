import json
import os
import sys
import time

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
print("record dir:", o.request("GetRecordDirectory"))
print("start record:", o.request("StartRecord"))
time.sleep(6)
st = o.request("GetRecordStatus")
print("record status while active:", {k: st.get(k) for k in ("outputActive", "outputPaused", "outputTimecode", "outputDuration", "outputBytes")})
stats = o.request("GetStats")
print("stats while recording:", {k: stats.get(k) for k in ("activeFps", "averageFrameRenderTime", "cpuUsage", "memoryUsage", "outputSkippedFrames", "outputTotalFrames", "renderSkippedFrames")})
stop = o.request("StopRecord")
print("stop record:", stop)
time.sleep(1)
if stop.get("outputPath"):
    p = stop["outputPath"]
    print("file exists:", os.path.exists(p), "bytes:", os.path.getsize(p) if os.path.exists(p) else None, "path:", p)
o.close()

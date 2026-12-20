import ctypes
import sys
import time
from ctypes import wintypes

sys.path.insert(0, r"E:\model\tools")
sys.stdout.reconfigure(encoding="utf-8")
from obs_ctl import Obs

o = Obs()
try:
    r = o.request("OpenVideoMixProjector", {"videoMixType": "OBS_WEBSOCKET_VIDEO_MIX_TYPE_PROGRAM", "monitorIndex": -1})
    print("OpenVideoMixProjector:", r)
except Exception as e:
    print("projector request failed:", repr(e))
time.sleep(2)

# Enumerate visible top-level windows (read-only) to confirm the projector window title.
user32 = ctypes.windll.user32
EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def title_of(hwnd):
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


def class_of(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def cb(hwnd, lparam):
    title = title_of(hwnd)
    if user32.IsWindowVisible(hwnd) and title and ("OBS" in title or "直播" in title or "Balatro" in title or "OBS Projector" in title):
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        print("WINDOW", hwnd, repr(title), class_of(hwnd), (rect.right - rect.left, rect.bottom - rect.top))
    return True


user32.EnumWindows(EnumWindowsProc(cb), 0)
o.close()

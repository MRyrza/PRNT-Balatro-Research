import ctypes
import sys
from ctypes import wintypes

sys.stdout.reconfigure(encoding="utf-8")
user32 = ctypes.windll.user32
EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def title(h):
    n = user32.GetWindowTextLengthW(h)
    b = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(h, b, n + 1)
    return b.value


handles = []


def cb(h, lp):
    t = title(h)
    if user32.IsWindowVisible(h) and "投影" in t and "输出" in t:
        handles.append(h)
    return True


user32.EnumWindows(EnumWindowsProc(cb), 0)
print("projector windows:", [hex(h) for h in handles])
for h in handles:
    # Target a 1600x900 client area. SWP_NOZORDER | SWP_NOACTIVATE.
    user32.SetWindowPos(h, 0, 80, 80, 1600, 900, 0x0004 | 0x0010)
    rc = wintypes.RECT()
    user32.GetClientRect(h, ctypes.byref(rc))
    cw, ch = rc.right - rc.left, rc.bottom - rc.top
    outer = wintypes.RECT()
    user32.GetWindowRect(h, ctypes.byref(outer))
    dw = (outer.right - outer.left) - cw
    dh = (outer.bottom - outer.top) - ch
    user32.SetWindowPos(h, 0, 80, 80, 1600 + dw, 900 + dh, 0x0004 | 0x0010)
    user32.GetClientRect(h, ctypes.byref(rc))
    user32.GetWindowRect(h, ctypes.byref(outer))
    print("resized", hex(h), "outer", (outer.left, outer.top, outer.right - outer.left, outer.bottom - outer.top), "client", (rc.right - rc.left, rc.bottom - rc.top), "title", title(h))

import ctypes, sys
from ctypes import wintypes
sys.stdout.reconfigure(encoding="utf-8")
user32=ctypes.windll.user32
EnumWindowsProc=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def title(h):
    n=user32.GetWindowTextLengthW(h); b=ctypes.create_unicode_buffer(n+1); user32.GetWindowTextW(h,b,n+1); return b.value
def cls(h):
    b=ctypes.create_unicode_buffer(256); user32.GetClassNameW(h,b,256); return b.value
out=[]
def cb(h,lp):
    t=title(h)
    if t and (user32.IsWindowVisible(h)):
        pid=wintypes.DWORD(); user32.GetWindowThreadProcessId(h,ctypes.byref(pid))
        if pid.value in (35784,) or '投影' in t or '直播' in t or 'OBS' in t:
            r=wintypes.RECT(); user32.GetWindowRect(h,ctypes.byref(r))
            out.append((pid.value,hex(h),t,cls(h),(r.left,r.top,r.right,r.bottom)))
    return True
user32.EnumWindows(EnumWindowsProc(cb),0)
for x in out: print(x)
# screen metrics
print('screen', user32.GetSystemMetrics(0), user32.GetSystemMetrics(1), 'virtual', user32.GetSystemMetrics(78), user32.GetSystemMetrics(79))

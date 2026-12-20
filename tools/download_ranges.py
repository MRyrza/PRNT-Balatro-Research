"""Parallel ranged downloader for the PyTorch cu130 Windows wheel.

Usage: python download_ranges.py URL TOTAL SHA256 OUT [WORKERS]
Resumes partial range files by checking their sizes.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import os
import sys
import threading
import time
import urllib.request

URL = sys.argv[1]
TOTAL = int(sys.argv[2])
EXPECTED_SHA256 = sys.argv[3]
OUT = sys.argv[4]
WORKERS = int(sys.argv[5]) if len(sys.argv) > 5 else 8
PARTS = OUT + ".parts"
os.makedirs(PARTS, exist_ok=True)

chunk = (TOTAL + WORKERS - 1) // WORKERS
lock = threading.Lock()
done_bytes = 0
for i in range(WORKERS):
    start = i * chunk
    end = min(TOTAL - 1, start + chunk - 1)
    p = os.path.join(PARTS, f"part{i:02d}")
    if os.path.exists(p):
        done_bytes += os.path.getsize(p)


def download_range(i: int) -> None:
    global done_bytes
    start = i * chunk
    end = min(TOTAL - 1, start + chunk - 1)
    want = end - start + 1
    part = os.path.join(PARTS, f"part{i:02d}")
    pos = start
    if os.path.exists(part):
        have = os.path.getsize(part)
        if have > want:
            os.remove(part)
            have = 0
        pos = start + have
    while pos <= end:
        length = end - pos + 1
        req = urllib.request.Request(
            URL,
            headers={
                "Range": f"bytes={pos}-{end}",
                "User-Agent": "Mozilla/5.0 (torch-wheel-downloader)",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status != 206:
                    raise RuntimeError(f"expected 206, got {resp.status}")
                with open(part, "ab") as fh:
                    while True:
                        block = resp.read(1024 * 1024)
                        if not block:
                            break
                        fh.write(block)
                        with lock:
                            done_bytes += len(block)
                        pos += len(block)
        except Exception as exc:  # retry, resuming from current file length
            print(f"worker {i}: retry after {type(exc).__name__}: {exc}", flush=True)
            time.sleep(3)
            if os.path.exists(part):
                pos = start + os.path.getsize(part)
    if os.path.getsize(part) != want:
        raise RuntimeError(f"part {i} size mismatch: {os.path.getsize(part)} vs {want}")


stop = threading.Event()


def monitor() -> None:
    t0 = time.time()
    while not stop.wait(10):
        with lock:
            d = done_bytes
        dt = time.time() - t0
        rate = d / max(dt, 1) / 1024 / 1024
        pct = 100.0 * d / TOTAL
        print(f"progress {pct:5.1f}%  {d/1024/1024:8.1f} / {TOTAL/1024/1024:.1f} MiB  avg {rate:5.2f} MiB/s", flush=True)


print(f"downloading {URL} -> {OUT} with {WORKERS} workers, already={done_bytes/1024/1024:.1f} MiB", flush=True)
mon = threading.Thread(target=monitor, daemon=True)
mon.start()
with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
    list(ex.map(download_range, range(WORKERS)))
stop.set()

print("assembling...", flush=True)
h = hashlib.sha256()
with open(OUT, "wb") as out:
    for i in range(WORKERS):
        part = os.path.join(PARTS, f"part{i:02d}")
        with open(part, "rb") as fh:
            while True:
                block = fh.read(4 * 1024 * 1024)
                if not block:
                    break
                out.write(block)
                h.update(block)
size = os.path.getsize(OUT)
digest = h.hexdigest()
print(f"assembled size={size} sha256={digest}", flush=True)
if size != TOTAL:
    raise SystemExit(f"size mismatch {size} != {TOTAL}")
if digest != EXPECTED_SHA256.lower():
    raise SystemExit(f"sha256 mismatch {digest} != {EXPECTED_SHA256}")
print("DOWNLOAD_OK", flush=True)

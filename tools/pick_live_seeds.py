"""Pick fresh, never-used 8-char Balatro seeds from the FINAL-3000 list.

Usage: python pick_live_seeds.py <output_queue_file> [count]
"""
from __future__ import annotations

import glob
import json
import os
import random
import re
import sys

BASE = r"E:\model"
FINAL_JSON = os.path.join(BASE, "runs", "stage1-eval-final-latest-model.json")
LOG_GLOB = os.path.join(BASE, "logs", "live-*.log")
QUEUE_GLOB = os.path.join(BASE, "runs", "live-seed-queue*.txt")
AUTO_GLOB = os.path.join(BASE, "runs", "live-auto-queue-*.txt")
SEED_RE = re.compile(r"seed=([A-Z0-9]{8})")
FILE_SEED_RE = re.compile(r"-([A-Z0-9]{8})\.log$")


def read_text_auto(path: str) -> str:
    """Our PowerShell */>> log redirection may write UTF-16LE; handle UTF-8/16 BOMs."""
    raw = open(path, "rb").read()
    if raw[:2] == b"\xff\xfe":
        return raw.decode("utf-16", errors="replace")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw.decode("utf-8-sig", errors="replace")
    return raw.decode("utf-8", errors="replace")


def read_used() -> set[str]:
    used: set[str] = set()
    for pattern in (LOG_GLOB, QUEUE_GLOB, AUTO_GLOB):
        for f in glob.glob(pattern):
            try:
                text = read_text_auto(f)
                used |= set(SEED_RE.findall(text))
                used |= set(FILE_SEED_RE.findall(os.path.basename(f)))
            except OSError:
                pass
    return used


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    data = json.load(open(FINAL_JSON, encoding="utf-8"))
    all_seeds = list(dict.fromkeys(data["seeds"]))
    used = read_used()
    available = [s for s in all_seeds if s not in used]
    rng = random.SystemRandom()
    rng.shuffle(available)
    picked = available[:count]
    if len(picked) < count:
        raise SystemExit(f"only {len(picked)} fresh seeds left in FINAL-3000 set; used={len(used)}")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(picked) + "\n")
    print("PICKED", ",".join(picked), "used_before", len(used), "to", out, flush=True)


if __name__ == "__main__":
    main()

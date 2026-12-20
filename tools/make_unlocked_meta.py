"""Create a reversible fully-unlocked-for-demo meta.jkr.

The original file is never touched by this script; it reads the current meta.jkr,
adds the conditionally locked centers (the 11 missing Jokers and v_illusion) to the
`unlocked` map in the decoded Lua table, and writes a raw-deflate encoded copy.
"""
from __future__ import annotations

import json
import os
import re
import sys
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SRC = Path(os.environ["APPDATA"]) / "Balatro" / "1" / "meta.jkr"
CENTERS = Path(r"E:\model\PRNT\.venv\Lib\site-packages\jackdaw\engine\data\centers.json")
OUT = Path(r"E:\model\runs\meta-unlocked-demo.jkr")
BACKUP = Path(r"E:\model\runs\meta-before-demo.jkr")

raw = SRC.read_bytes()
BACKUP.write_bytes(raw)
text = zlib.decompress(raw, -15).decode("utf-8")

marker = '["unlocked"]={'
pos = text.index(marker) + len(marker)
depth = 1
i = pos
while depth > 0:
    if text[i] == "{":
        depth += 1
    elif text[i] == "}":
        depth -= 1
    i += 1
seg = text[pos : i - 1]
have = set(re.findall(r'\["([^"]+)"\]=true', seg))

centers = json.loads(CENTERS.read_text(encoding="utf-8"))
missing = [
    k for k, v in centers.items() if v.get("unlocked") is False and k not in have
]
print("missing conditional:", missing)
add = "".join(f'["{k}"]=true,' for k in missing)
new_text = text[: pos + len(seg)] + add + text[pos + len(seg):]
# sanity: the resulting file decompresses and contains every added key
compressor = zlib.compressobj(9, zlib.DEFLATED, -15)
new_raw = compressor.compress(new_text.encode("utf-8")) + compressor.flush()
OUT.write_bytes(new_raw)
check = zlib.decompress(OUT.read_bytes(), -15).decode("utf-8")
pos2 = check.index(marker) + len(marker)
depth = 1
j = pos2
while depth > 0:
    if check[j] == "{":
        depth += 1
    elif check[j] == "}":
        depth -= 1
    j += 1
have2 = set(re.findall(r'\["([^"]+)"\]=true', check[pos2 : j - 1]))
assert set(missing) <= have2, "unlock insertion failed"
print("wrote", OUT, "bytes", len(new_raw), "unlocked keys now", len(have2))
print("original backup", BACKUP, "bytes", len(raw))

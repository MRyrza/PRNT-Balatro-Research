"""Serve the local transparent overlay and live training stats for OBS browser source.

Reads overlay_config.json next to this file so the active PRNT run can be changed
without editing HTML. The config is re-read on every request.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
HTML_PATH = HERE / "overlay.html"
CONFIG_PATH = HERE / "overlay_config.json"
DEFAULT_SUCCESSOR = "waiting"


def read_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def latest_stats() -> dict:
    cfg = read_config()
    out: dict = {
        "step": None, "sps": None, "update": None, "eval_win_rate": None,
        "eval_mean_ante": None, "train_mean_ante": None, "train_win_rate": None,
    }
    for k in ("stage_label", "target_label", "badge_extra", "truth", "footer"):
        if cfg.get(k) is not None:
            out[k] = cfg[k]
    record_path = HERE / cfg.get("live_record_path", "live_record.json")
    try:
        if record_path.is_file():
            # Accept both BOM and non-BOM files (PowerShell's Set-Content may add a BOM).
            out["live_record"] = json.loads(record_path.read_text(encoding="utf-8-sig"))
    except Exception:
        pass
    metrics_path = Path(cfg.get("metrics_path", ""))
    if not metrics_path.is_file():
        return out
    rows = []
    try:
        for line in metrics_path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    except OSError:
        return out
    if not rows:
        return out
    last = rows[-1]
    out.update({k: last.get(k) for k in ("step", "sps", "update", "train_mean_ante", "train_win_rate")})
    ev = [r for r in rows if r.get("eval_win_rate") is not None]
    if ev:
        e = ev[-1]
        out["eval_win_rate"] = e.get("eval_win_rate")
        out["eval_mean_ante"] = e.get("eval_mean_ante")
        out["eval_split"] = e.get("eval_split")
    return out


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path in ("/", "/overlay.html"):
            body = HTML_PATH.read_bytes()
            ctype = "text/html; charset=utf-8"
        elif path == "/data.json":
            body = json.dumps(latest_stats(), ensure_ascii=False).encode("utf-8")
            ctype = "application/json; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        pass


if __name__ == "__main__":
    print("overlay server on http://127.0.0.1:8771/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8771), Handler).serve_forever()

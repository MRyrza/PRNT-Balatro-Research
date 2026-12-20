"""Small obs-websocket v5 client for the local OBS Studio instance.

Usage:
  python obs_ctl.py GetVersion
  python obs_ctl.py CreateScene '{"sceneName": "..."}'

The websocket password is read from the local OBS configuration at runtime and is
never printed. This is a local automation helper, not a chat-facing secret store.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
import uuid

import websocket


class ObsError(RuntimeError):
    pass


class Obs:
    def __init__(self, host: str = "127.0.0.1", port: int = 4455, timeout: float = 15.0):
        cfg_path = os.path.join(os.environ["APPDATA"], "obs-studio", "plugin_config", "obs-websocket", "config.json")
        with open(cfg_path, "r", encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.ws = websocket.create_connection(f"ws://{host}:{port}", timeout=timeout)
        hello = json.loads(self.ws.recv())
        if hello.get("op") != 0:
            raise ObsError(f"expected Hello (op 0), got {hello}")
        d = hello["d"]
        self.rpc_version = d["rpcVersion"]
        identify = {"rpcVersion": self.rpc_version}
        if "authentication" in d:
            salt = d["authentication"]["salt"]
            challenge = d["authentication"]["challenge"]
            secret = base64.b64encode(hashlib.sha256((cfg["server_password"] + salt).encode()).digest()).decode()
            auth = base64.b64encode(hashlib.sha256((secret + challenge).encode()).digest()).decode()
            identify["authentication"] = auth
        self.ws.send(json.dumps({"op": 1, "d": identify}))
        identified = json.loads(self.ws.recv())
        if identified.get("op") != 2:
            raise ObsError(f"expected Identified (op 2), got op {identified.get('op')}: {identified.get('d')}")

    def request(self, request_type: str, request_data: dict | None = None):
        rid = str(uuid.uuid4())
        payload = {"op": 6, "d": {"requestType": request_type, "requestId": rid}}
        if request_data is not None:
            payload["d"]["requestData"] = request_data
        self.ws.send(json.dumps(payload))
        deadline = time.time() + 30
        while time.time() < deadline:
            self.ws.settimeout(max(0.1, deadline - time.time()))
            raw = self.ws.recv()
            if not raw:
                raise ObsError("websocket closed")
            msg = json.loads(raw)
            if msg.get("op") == 7 and msg.get("d", {}).get("requestId") == rid:
                status = msg["d"].get("requestStatus", {})
                if not status.get("result"):
                    raise ObsError(f"{request_type} failed: {status}")
                return msg["d"].get("responseData", {})
        raise ObsError(f"timed out waiting for {request_type}")

    def close(self) -> None:
        try:
            self.ws.close()
        except Exception:
            pass


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    request_type = sys.argv[1]
    data = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    client = Obs()
    try:
        result = client.request(request_type, data)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()

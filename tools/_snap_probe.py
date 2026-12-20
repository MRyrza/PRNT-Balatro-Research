import sys,json,torch,numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from prnt.env import FastBalatroVecEnv
env=FastBalatroVecEnv(num_envs=1,back_keys=["b_blue"],stakes=[8],num_threads=1)
b=env.reset(seeds=["NMVYDJCM"])
s=json.loads(env.snapshot_env(0))
print("phase",s.get("phase"))
print("keys",list(s.keys()))
for k,v in s.items():
    if isinstance(v,dict): print(k,"dict keys",list(v.keys())[:20])
print("areas keys",list((s.get("areas") or {}).keys()))
print("jokers sample",json.dumps((s.get("areas") or {}).get("jokers"),ensure_ascii=False)[:600])
print("game sample",json.dumps(s.get("game"),ensure_ascii=False)[:500])

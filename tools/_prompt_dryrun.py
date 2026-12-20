import sys,json,torch,numpy as np
sys.path.insert(0,r"E:\model\tools"); sys.path.insert(0,r"E:\model\PRNT\src")
sys.stdout.reconfigure(encoding="utf-8")
import qwen_l1_rerank_eval as Q
from prnt.env import FastBalatroVecEnv
from prnt.replay import format_state
from prnt.model import BalatroEntityNet,ModelConfig
ck=torch.load(r"E:\model\PRNT\runs\stage4\best.pt",map_location="cpu",weights_only=False)
m=BalatroEntityNet(ModelConfig(**ck["model_config"])); m.load_state_dict(ck["ema"]); m.cuda().eval()
env=FastBalatroVecEnv(num_envs=1,back_keys=["b_blue"],stakes=[8],num_threads=1,auto_reset=False)
b=env.reset(seeds=["MZVP6HKE"])
for step in range(15):
    g=torch.from_numpy(b.global_feats).cuda(); tv=torch.from_numpy(b.tok_valid).cuda(); tk=torch.from_numpy(b.tok_kind).cuda(); tc=torch.from_numpy(b.tok_center).cuda(); ts=torch.from_numpy(b.tok_slot).cuda(); tf=torch.from_numpy(b.tok_feats).cuda(); pr=torch.from_numpy(b.play_previews).cuda(); mk=torch.from_numpy(b.action_mask).cuda()
    with torch.inference_mode(): logits,_,_,_,_=m(g,tv,tk,tc,ts,tf,pr,mk)
    probs=torch.softmax(logits[0],dim=-1).cpu().numpy(); legal=np.flatnonzero(b.action_mask[0]); top=legal[np.argsort(-probs[legal])][:5]
    if bool(b.is_macro[0]):
        snap=json.loads(env.snapshot_env(0)); st=format_state(snap,b,step_count=step,done=False,won=False,last_played_cards=[])
        if st["phase"] in Q.LLM_PHASES:
            summ=Q.state_summary(st,snap); cands=Q.candidate_lines([int(x) for x in top],probs,snap,b.play_previews[0]); msgs=Q.build_messages(summ,cands)
            print("=== PROMPT at step",step,"phase",st["phase"],"chars",len(summs) if False else len(msgs[1]["content"]),"===")
            print(msgs[1]["content"])
            if step>2: break
    a=int(np.argmax(np.where(b.action_mask[0],probs,-1))); b=env.step(np.array([a],dtype=np.int64))
    if bool((b.terminated|b.truncated)[0]): break

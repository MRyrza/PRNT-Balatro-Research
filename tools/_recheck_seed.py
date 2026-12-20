import json,sys,torch,numpy as np
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json",encoding="utf-8"))
idx=j["seeds"].index("8HLL3P7F"); print("seed index",idx,"outcome",j["outcomes"][idx])
from prnt.model import BalatroEntityNet,ModelConfig
from prnt.env import FastBalatroVecEnv
ck=torch.load(r"E:\model\PRNT\runs\stage1\latest.pt",map_location="cpu",weights_only=False)
m=BalatroEntityNet(ModelConfig(**ck["model_config"])); m.load_state_dict(ck["model"]); m.cuda().eval()
env=FastBalatroVecEnv(num_envs=1,back_keys=["b_red"],stakes=[1],num_threads=1,max_free_moves=6,zero_previews=False,auto_reset=False)
b=env.reset(seeds=["8HLL3P7F"]); fin=False; steps=0
with torch.inference_mode():
  while not fin:
    g=torch.from_numpy(b.global_feats).cuda(); tv=torch.from_numpy(b.tok_valid).cuda(); tk=torch.from_numpy(b.tok_kind).cuda(); tc=torch.from_numpy(b.tok_center).cuda(); ts=torch.from_numpy(b.tok_slot).cuda(); tf=torch.from_numpy(b.tok_feats).cuda(); pr=torch.from_numpy(b.play_previews).cuda(); mk=torch.from_numpy(b.action_mask).cuda()
    logits,_,_,_,_=m(g,tv,tk,tc,ts,tf,pr,mk)
    a=logits.argmax(dim=-1).cpu().numpy().astype(np.int64)
    b=env.step(a); steps+=1
    if bool((b.terminated|b.truncated)[0]): fin=True
print("direct sim outcome:",bool(b.ep_won[0]),"ante",float(b.ep_ante[0]),"rounds",float(b.ep_rounds[0]),"steps",steps)

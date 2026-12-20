import torch,sys,collections,os
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\model\refs\balatro-ai\balatro_v4_mod_bundle\model_ema.pt"
try:
    c=torch.load(p,map_location="cpu",weights_only=True)
    print(type(c), len(c) if hasattr(c,"__len__") else "")
    if isinstance(c,dict):
        ks=list(c.keys()); print("top keys",ks[:20], "n",len(ks)); 
        for k in ks[:10]: print(" ",k,getattr(c[k],"shape",None),type(c[k]))
        print("total_params",sum(v.numel() for v in c.values() if torch.is_tensor(v)))
except Exception as e: print("ERR",repr(e))

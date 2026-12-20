import inspect,time,torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sig=inspect.signature(AutoModelForCausalLM.from_pretrained)
print("has use_kernels", "use_kernels" in sig.parameters)
print([p for p in sig.parameters if 'kernel' in p.lower()])
t=time.time()
try:
    m=AutoModelForCausalLM.from_pretrained(r"E:\model\models\Qwen2.5-1.5B-Instruct", local_files_only=True, dtype=torch.bfloat16, device_map="cuda", use_kernels=False)
    print("LOADED",round(time.time()-t,1),"s")
    print("device",next(m.parameters()).device)
except Exception as e:
    import traceback; traceback.print_exc()

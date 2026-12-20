import json,sys,collections
sys.stdout.reconfigure(encoding="utf-8")
s=json.load(open(r"E:\model\runs\qwen-l1-pilot-every5-n20-thr90-promptB.json",encoding="utf-8"))
print(s["wins"],"/",s["n"],"calls",s["total_llm_calls"],"overrides",s["total_overrides"],"mean_ante",s["mean_ante"])
idxs=collections.Counter()
for ex in s["override_examples"]:
    idxs[ex["candidate_labels"].index(ex["chosen_label"])]+=1
print("override index dist",dict(idxs))
for ex in s["override_examples"][:6]: print(ex["prnt_label"],"->",ex["chosen_label"])

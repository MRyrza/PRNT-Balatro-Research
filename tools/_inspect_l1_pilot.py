import json,sys,collections
sys.stdout.reconfigure(encoding="utf-8")
s=json.load(open(r"E:\model\runs\qwen-l1-pilot-every5-n20-thr90.json",encoding="utf-8"))
b=json.load(open(r"E:\model\runs\qwen-l1-baseline-every5-n20.json",encoding="utf-8"))
print("LLM wins",s["wins"],"base wins",b["wins"],"calls",s["total_llm_calls"],"overrides",s["total_overrides"])
print("macro_multi",s["macro_multi"],"by_phase",s["macro_multi_by_phase"],"eligible",s["eligible_by_phase"])
print("per_seed compare:")
for x,y in zip(b["per_game"],s["per_game"]):
    print(x["seed"],"base",int(x["ante"]),int(x["rounds"]),x["won"],"| llm",int(y["ante"]),int(y["rounds"]),y["won"],"calls",y["llm_calls"],"overr",y["overrides"])
print("override examples:")
for ex in s["override_examples"][:10]:
    print("---",ex["seed"],ex["step"],ex["phase"]); print(" P:",ex["prnt_label"]); print(" L:",ex["chosen_label"]); print(" cands:",ex["candidate_labels"])

import json,sys
sys.stdout.reconfigure(encoding="utf-8")
b=json.load(open(r"E:\model\runs\qwen-l1-baseline-every5-n20.json",encoding="utf-8"))
print("baseline first games",[(x["seed"],x["won"],x["ante"],x["rounds"],x["steps"]) for x in b["per_game"][:5]])
s=json.load(open(r"E:\model\runs\qwen-l1-llm-smoke1.json",encoding="utf-8"))
print("smoke",{k:s[k] for k in ("wins","n","mean_ante","total_llm_calls","total_overrides","avg_llm_latency_s","elapsed_s")})
print("per_game",s["per_game"])
for ex in s["override_examples"]:
    print("---",ex["seed"],ex["step"],ex["phase"]); print("  P:",ex["prnt_label"]); print("  L:",ex["chosen_label"]); print("  cands:",ex["candidate_labels"])

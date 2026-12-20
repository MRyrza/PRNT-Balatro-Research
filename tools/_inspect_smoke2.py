import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=json.load(open(r"E:\model\runs\qwen-l1-llm-smoke2.json",encoding="utf-8"))
for k in ("wins","mean_ante","mean_rounds","total_llm_calls","total_overrides","macro_multi","macro_multi_by_phase","eligible_by_phase","avg_llm_latency_s","elapsed_s"): print(k,s.get(k))
for ex in s["override_examples"][:8]:
    print("---",ex["seed"],ex["step"],ex["phase"]); print(" P:",ex["prnt_label"]); print(" L:",ex["chosen_label"]); print(" cands:",ex["candidate_labels"])

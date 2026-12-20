import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=json.load(open(r"E:\model\runs\qwen-l1-pilot-every5-n100-thr90-promptB.json",encoding="utf-8"))
print("llm",{k:s[k] for k in ("wins","n","mean_ante","total_llm_calls","total_overrides","avg_llm_latency_s","elapsed_s")})
base={x["seed"]:x["won"] for x in s["per_game"]} # placeholder
j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8")); b={j["seeds"][i]:j["outcomes"][i] for i in s["seed_indices"]}
lw={x["seed"]:x["won"] for x in s["per_game"]}
print("base",sum(b.values()),"llm",sum(lw.values()),"both",sum(1 for k in b if b[k] and lw[k]),"base_only",sum(1 for k in b if b[k] and not lw[k]),"llm_only",sum(1 for k in lw if lw[k] and not b[k]))
# mean ante base from separate baseline? not available; use last baseline N20 mean
print("baseline n20 mean",json.load(open(r"E:\model\runs\qwen-l1-baseline-every5-n20.json",encoding="utf-8"))["mean_ante"])

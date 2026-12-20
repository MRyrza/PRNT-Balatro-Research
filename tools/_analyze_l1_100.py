import json,sys,collections
sys.stdout.reconfigure(encoding="utf-8")
for fn in ("qwen-l1-pilot-every5-n100-thr90.json","qwen-l1-pilot-every5-n100-thr75.json"):
    s=json.load(open(r"E:\model\runs"+chr(92)+fn,encoding="utf-8")); b=json.load(open(r"E:\model\runs\qwen-l1-baseline-every5-n20.json",encoding="utf-8"))
    print("===",fn,s["wins"],"/",s["n"],"calls",s["total_llm_calls"],"overrides",s["total_overrides"],"mean_ante",round(s["mean_ante"],2))
    idxs=collections.Counter()
    for ex in s["override_examples"]:
        try: k=ex["candidate_labels"].index(ex["chosen_label"]); idxs[k]+=1
        except ValueError: pass
    print("override index dist (first100 examples)",dict(idxs))
    # wins overlap using baseline by seed map from full 500? baseline 100 every5 from eval500 file
    j=json.load(open(r"E:\model\runs\bluegold-eval500-stage4best_ema.json",encoding="utf-8")); base={j["seeds"][i]:j["outcomes"][i] for i in s["seed_indices"]}
    lw={x["seed"]:x["won"] for x in s["per_game"]}
    print("base",sum(base.values()),"llm",sum(lw.values()),"both",sum(1 for k in base if base[k] and lw[k]),"base_only",sum(1 for k in base if base[k] and not lw[k]),"llm_only",sum(1 for k in base if lw[k] and not base[k]))

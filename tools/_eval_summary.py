import json,sys
sys.stdout.reconfigure(encoding="utf-8")
j=json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json",encoding="utf-8"))
print("n",j["n"],"wins",j["wins"],"rate",j["win_rate"],"ci",j["ci_low"],j["ci_high"],"mean_ante",j["mean_ante"],"elapsed",j["elapsed_s"])
wins=[(i,s) for i,(s,o) in enumerate(zip(j["seeds"],j["outcomes"])) if o]
print("first 15 winning seeds:", wins[:15])
print("some spaced:", wins[::max(1,len(wins)//8)][:8])

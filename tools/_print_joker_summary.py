import json,sys
sys.path.insert(0,r"E:\model\PRNT\src")
sys.stdout.reconfigure(encoding="utf-8")
from prnt.replay import center_name
j=json.load(open(r"E:\model\runs\joker-preference-stage3-latest-blue-gold.json",encoding="utf-8"))
print("n_games",j["n_games"],"wins",j["wins"],"mean_steps",round(j["mean_steps"],1),"elapsed",round(j["elapsed_sec"],1))
print("TOP ACQUIRED:")
for k,v in list(j["acquired_games"].items())[:20]: print(f"  {k} | {center_name(k)} | {v}/50")
print("TOP FINAL OWNED:")
for k,v in list(j["final_owned_games"].items())[:20]: print(f"  {k} | {center_name(k)} | {v}/50")
print("count hist",j["final_joker_count_hist"])

import sys, json, torch
sys.stdout.reconfigure(encoding="utf-8")
rows=[json.loads(l) for l in open(r"E:\model\PRNT\runs\stage1\metrics.jsonl",encoding="utf-8") if l.strip()]
print("updates",len(rows),"first step",rows[0]["step"],"last step",rows[-1]["step"])
ev=[r for r in rows if r.get("eval_win_rate") is not None]
for r in ev: print(f"EVAL upd={int(r['update'])} step={int(r['step'])} win={r['eval_win_rate']*100:.2f}% mean_ante={r['eval_mean_ante']:.2f} rounds={r['eval_mean_rounds']:.2f}")
best=max(ev,key=lambda r:(r["eval_win_rate"],r["eval_mean_ante"])); print("best dev eval",best["update"],best["step"],best["eval_win_rate"],best["eval_mean_ante"])
for fn in ("best.pt","latest.pt"):
    c=torch.load(r"E:\model\PRNT\runs\stage1\\"+fn,map_location="cpu",weights_only=False)
    print(fn, {k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})
print("last train", {k:rows[-1].get(k) for k in ("update","step","sps","train_win_rate","train_mean_ante","train_mean_rounds","approx_kl","ent_tac","ent_mac")})

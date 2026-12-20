import sys,json,torch
sys.stdout.reconfigure(encoding="utf-8")
for stage in ("stage2",):
    rows=[json.loads(l) for l in open(rf"E:\model\PRNT\runs\{stage}\metrics.jsonl",encoding="utf-8") if l.strip()]
    print(stage,"updates",len(rows),"first_step",rows[0]["step"],"last_step",rows[-1]["step"],"last_update",rows[-1]["update"])
    ev=[r for r in rows if r.get("eval_win_rate") is not None]
    print("eval_count",len(ev),"max_eval",max(r["eval_win_rate"] for r in ev),"last_eval",ev[-1]["eval_win_rate"],ev[-1]["eval_mean_ante"])
    for r in ev: print(f"  EVAL upd={int(r['update'])} step={int(r['step'])} win={r['eval_win_rate']*100:.2f}% mean_ante={r['eval_mean_ante']:.2f}")
    for fn in ("best.pt","latest.pt"):
        c=torch.load(rf"E:\model\PRNT\runs\{stage}\{fn}",map_location="cpu",weights_only=False)
        print(fn,{k:c.get(k) for k in ("global_step","update_idx","best_win_rate")})

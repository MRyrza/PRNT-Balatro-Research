"""Evaluate a PRNT checkpoint (or a uniform-random legal-action policy) on one deck/stake.

Writes a JSON report with per-seed outcomes so results can be independently re-aggregated.
Run with the PRNT virtualenv Python, from any working directory.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import torch

from prnt.env import FastBalatroVecEnv
from prnt.model import BalatroEntityNet, ModelConfig
from prnt.seeds import SPLIT_ALIASES, SPLIT_MAP, split_sha256, wilson_ci


def load_weights(path: Path, weights: str, device: torch.device):
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    cfg = ModelConfig(**ckpt["model_config"])
    model = BalatroEntityNet(cfg)
    wanted = weights if weights in ckpt else ("ema" if "ema" in ckpt else "model")
    state = ckpt[wanted]
    cleaned = {k.removeprefix("_orig_mod."): v for k, v in state.items()}
    model.load_state_dict(cleaned)
    model.to(device)
    model.eval()
    return model, ckpt, wanted


@torch.inference_mode()
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", choices=["model", "random"], required=True)
    ap.add_argument("--checkpoint", type=Path)
    ap.add_argument("--weights", choices=["model", "ema"], default="model")
    ap.add_argument("--split", default="final")
    ap.add_argument("--limit", type=int, default=3000)
    ap.add_argument("--back", default="b_red")
    ap.add_argument("--stake", type=int, default=1)
    ap.add_argument("--batch-envs", type=int, default=256)
    ap.add_argument("--num-threads", type=int, default=16)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    split = SPLIT_ALIASES.get(args.split, args.split)
    seeds_all = SPLIT_MAP[split]
    seeds = list(seeds_all[: args.limit])
    total = len(seeds)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = None
    ckpt_info = {}
    if args.policy == "model":
        if not args.checkpoint:
            raise SystemExit("--checkpoint is required for --policy model")
        model, ckpt, used_weights = load_weights(args.checkpoint, args.weights, device)
        ckpt_info = {
            "checkpoint": str(args.checkpoint),
            "weights": used_weights,
            "global_step": int(ckpt.get("global_step", 0)),
            "update_idx": int(ckpt.get("update_idx", 0)),
        }
        print(f"Loaded {args.checkpoint} weights={used_weights} step={ckpt_info['global_step']:,} device={device}", flush=True)

    rng = np.random.default_rng(args.seed)
    outcomes: list[bool] = []
    antes: list[float] = []
    rounds: list[float] = []
    t0 = time.time()
    offset = 0
    while offset < total:
        chunk = seeds[offset : offset + args.batch_envs]
        k = len(chunk)
        env = FastBalatroVecEnv(
            num_envs=k,
            back_keys=[args.back],
            stakes=[args.stake],
            num_threads=min(args.num_threads, k),
            max_free_moves=6,
            zero_previews=False,
            auto_reset=False,
        )
        batch = env.reset(seeds=chunk)
        finished = np.zeros(k, dtype=np.bool_)
        chunk_won = np.zeros(k, dtype=np.bool_)
        chunk_ante = np.ones(k, dtype=np.float32)
        chunk_rounds = np.zeros(k, dtype=np.float32)
        while not bool(finished.all()):
            active_idx = np.flatnonzero(~finished)
            actions = np.zeros(k, dtype=np.int64)
            if model is not None:
                g = torch.from_numpy(batch.global_feats[active_idx]).to(device, non_blocking=True)
                tv = torch.from_numpy(batch.tok_valid[active_idx]).to(device, non_blocking=True)
                tk = torch.from_numpy(batch.tok_kind[active_idx]).to(device, non_blocking=True)
                tc = torch.from_numpy(batch.tok_center[active_idx]).to(device, non_blocking=True)
                ts = torch.from_numpy(batch.tok_slot[active_idx]).to(device, non_blocking=True)
                tf = torch.from_numpy(batch.tok_feats[active_idx]).to(device, non_blocking=True)
                pr = torch.from_numpy(batch.play_previews[active_idx]).to(device, non_blocking=True)
                mk = torch.from_numpy(batch.action_mask[active_idx]).to(device, non_blocking=True)
                logits, _, _, _, _ = model(g, tv, tk, tc, ts, tf, pr, mk)
                actions[active_idx] = logits.argmax(dim=-1).cpu().numpy()
            else:
                masks = batch.action_mask[active_idx]
                picked = []
                for row in masks:
                    valid = np.flatnonzero(row > 0)
                    if len(valid) == 0:
                        raise RuntimeError("Empty legal-action mask")
                    picked.append(int(rng.choice(valid)))
                actions[active_idx] = np.asarray(picked, dtype=np.int64)
            batch = env.step(actions)
            newly_done = (~finished) & (batch.terminated | batch.truncated)
            if bool(newly_done.any()):
                chunk_won[newly_done] = batch.ep_won[newly_done]
                chunk_ante[newly_done] = batch.ep_ante[newly_done]
                chunk_rounds[newly_done] = batch.ep_rounds[newly_done]
                finished |= newly_done
        outcomes.extend(bool(x) for x in chunk_won)
        antes.extend(float(x) for x in chunk_ante)
        rounds.extend(float(x) for x in chunk_rounds)
        offset += k
        wins_so_far = sum(outcomes)
        print(
            f"evaluated {offset}/{total} | wins={wins_so_far} ({100*wins_so_far/offset:.2f}%) | "
            f"mean_ante={np.mean(antes):.2f} | elapsed={time.time()-t0:.1f}s",
            flush=True,
        )

    wins = sum(outcomes)
    ci = wilson_ci(wins, total)
    elapsed = time.time() - t0
    report = {
        "policy": args.policy,
        "checkpoint": ckpt_info,
        "split": split,
        "split_sha256": split_sha256(SPLIT_MAP[split]),
        "limit": total,
        "back": args.back,
        "stake": args.stake,
        "n": total,
        "wins": wins,
        "win_rate": ci.rate,
        "ci_low": ci.low,
        "ci_high": ci.high,
        "mean_ante": float(np.mean(antes)),
        "max_ante": int(max(antes)),
        "mean_rounds": float(np.mean(rounds)),
        "elapsed_s": elapsed,
        "torch": torch.__version__,
        "device": str(device),
        "seeds": seeds,
        "outcomes": outcomes,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"RESULT policy={args.policy} back={args.back} stake={args.stake} split={split} "
        f"n={total} wins={wins} rate={ci.rate*100:.2f}% CI95=[{ci.low*100:.2f}%, {ci.high*100:.2f}%] "
        f"mean_ante={report['mean_ante']:.2f} max_ante={report['max_ante']} elapsed={elapsed:.1f}s -> {args.out}",
        flush=True,
    )


if __name__ == "__main__":
    main()

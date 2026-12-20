"""Estimate which Jokers the current PRNT policy picks, by replaying FINAL seeds.

This is an *analysis* script: it counts Jokers ever acquired (bought or picked from
packs) and Jokers held at the end of each game. It does not change training or
official evaluation numbers.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import time

import numpy as np
import torch

from prnt.env import FastBalatroVecEnv
from prnt.model import BalatroEntityNet, ModelConfig


def joker_keys(snapshot: dict) -> list[str]:
    out: list[str] = []
    for card in (snapshot.get("areas") or {}).get("jokers") or []:
        key = card.get("center") or card.get("key")
        if key:
            out.append(str(key))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--weights", choices=["model", "ema"], default="model")
    ap.add_argument("--back", default="b_blue")
    ap.add_argument("--stake", type=int, default=8)
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--out", default=r"E:\model\runs\joker-preference-stage3-latest-blue-gold.json")
    args = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    ck = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    cfg = ModelConfig(**ck["model_config"])
    model = BalatroEntityNet(cfg)
    model.load_state_dict(ck[args.weights])
    model.to(args.device)
    model.eval()

    seeds = json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json", encoding="utf-8"))["seeds"]
    seeds = list(seeds[: args.limit])
    env = FastBalatroVecEnv(
        num_envs=1, back_keys=[args.back], stakes=[args.stake], num_threads=2,
        max_free_moves=6, zero_previews=False, auto_reset=False, max_steps=2500,
    )
    acquired = collections.Counter()
    final_owned = collections.Counter()
    final_count = collections.Counter()
    wins = 0
    total_steps = 0
    examples = {}

    def to_torch(b):
        dev = args.device
        return (
            torch.from_numpy(b.global_feats).to(dev),
            torch.from_numpy(b.tok_valid).to(dev),
            torch.from_numpy(b.tok_kind).to(dev),
            torch.from_numpy(b.tok_center).to(dev),
            torch.from_numpy(b.tok_slot).to(dev),
            torch.from_numpy(b.tok_feats).to(dev),
            torch.from_numpy(b.play_previews).to(dev),
            torch.from_numpy(b.action_mask).to(dev),
        )

    with torch.inference_mode():
        for idx, seed in enumerate(seeds):
            b = env.reset(seeds=[seed])
            snap = json.loads(env.snapshot_env(0))
            prev = set(joker_keys(snap))
            seen = set(prev)
            last = set(prev)
            done = False
            steps = 0
            while not done:
                g, tv, tk, tc, ts, tf, pr, mk = to_torch(b)
                logits, _, _, _, _ = model(g, tv, tk, tc, ts, tf, pr, mk)
                action = logits.argmax(dim=-1).cpu().numpy().astype(np.int64)
                b = env.step(action)
                steps += 1
                snap = json.loads(env.snapshot_env(0))
                cur = set(joker_keys(snap))
                if cur:
                    last = cur
                new = cur - prev
                if new:
                    seen |= new
                    for k in new:
                        examples.setdefault(k, {"seed": seed, "step": steps})
                prev = cur
                done = bool((b.terminated | b.truncated)[0])
            won = bool(b.ep_won[0])
            wins += int(won)
            total_steps += steps
            for k in seen:
                acquired[k] += 1
            for k in last:
                final_owned[k] += 1
            final_count[len(last)] += 1
            if (idx + 1) % 10 == 0 or idx + 1 == len(seeds):
                print(f"[{idx+1}/{len(seeds)}] seed={seed} steps={steps} won={won} elapsed={time.time()-t0:.1f}s", flush=True)
            if (idx + 1) % 25 == 0:
                env = FastBalatroVecEnv(
                    num_envs=1, back_keys=[args.back], stakes=[args.stake], num_threads=2,
                    max_free_moves=6, zero_previews=False, auto_reset=False, max_steps=2500,
                )

    out = {
        "checkpoint": args.checkpoint, "weights": args.weights, "back": args.back, "stake": args.stake,
        "n_games": len(seeds), "wins": wins, "mean_steps": total_steps / max(1, len(seeds)),
        "acquired_games": dict(acquired.most_common()),
        "final_owned_games": dict(final_owned.most_common()),
        "final_joker_count_hist": dict(sorted(final_count.items())),
        "first_examples": examples,
        "elapsed_sec": time.time() - t0,
    }
    import os
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print("=== TOP ACQUIRED (games containing) ===")
    for k, v in acquired.most_common(20):
        print(f"{k}: {v}/{len(seeds)} games")
    print("=== TOP FINAL OWNED ===")
    for k, v in final_owned.most_common(20):
        print(f"{k}: {v}/{len(seeds)} games")
    print("out:", args.out, "elapsed", time.time() - t0)


if __name__ == "__main__":
    main()

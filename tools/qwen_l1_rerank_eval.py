"""L1 pilot: Qwen small LLM reranks PRNT's top macro actions on Blue/Gold.

Only macro phases `blind_select` and `shop` are delegated to the LLM; all
tactical card-play actions stay with PRNT (greedy). The LLM chooses among a
constrained top-k candidate menu and can only return a letter; any invalid
reply falls back to PRNT's top action (A). No hidden state (deck order / RNG)
is placed in the prompt; only public-format state fields are used.

Run from anywhere with the PRNT venv python.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, r"E:\model\PRNT\src")
from prnt.env import FastBalatroVecEnv  # noqa: E402
from prnt.model import BalatroEntityNet, ModelConfig  # noqa: E402
from prnt.replay import describe_action, format_state  # noqa: E402

LLM_PHASES = {"blind_select", "shop"}


def load_prnt_model(path: str, weights: str, device: torch.device) -> BalatroEntityNet:
    ck = torch.load(path, map_location="cpu", weights_only=False)
    mcfg = ModelConfig(**ck["model_config"])
    model = BalatroEntityNet(mcfg)
    state = ck["ema"] if weights == "ema" else ck["model"]
    model.load_state_dict(state)
    model.to(device).eval()
    return model


def entity_line(c: dict, *, with_cost: bool = False) -> str:
    bits = [f"[{c.get('index', '?')}] {c.get('name') or c.get('key') or '?'}"]
    if c.get("key"):
        bits.append(f"({c['key']})")
    if c.get("set"):
        bits.append(str(c["set"]))
    if with_cost and c.get("cost") is not None:
        bits.append(f"cost ${c['cost']}")
    summary = (c.get("summary") or "").strip()
    if summary:
        bits.append(summary)
    flags = []
    if c.get("edition"):
        flags.append(str(c["edition"]))
    if c.get("perishable"):
        flags.append(f"perishable {c.get('perish_tally')}")
    if c.get("rental"):
        flags.append("rental")
    if c.get("eternal"):
        flags.append("eternal")
    if c.get("debuff"):
        flags.append("debuffed")
    if flags:
        bits.append("[" + ", ".join(flags) + "]")
    return " ".join(bits)


def state_summary(st: dict, snap: dict) -> str:
    """Build a compact public-state summary from replay.format_state output."""
    L: list[str] = []
    L.append(
        f"Deck: {st.get('back_name')} (Blue Deck gives +1 hand each round) | "
        f"Stake: {st.get('stake_name')} (Gold Stake) | "
        f"Ante {st.get('ante')}/{st.get('win_ante')} | Round {st.get('round')} | phase {st.get('phase')}"
    )
    bd = st.get("blind") or {}
    if bd and st.get("phase") == "blind_select":
        L.append(
            f"Current blind: {bd.get('name')} ({bd.get('key')}), need {int(bd.get('chips') or 0)} chips, "
            f"boss={bool(bd.get('boss'))}, debuff={bd.get('debuff_desc') or 'none'}"
        )
    bs = st.get("blind_select") or []
    if bs:
        parts = []
        for b in bs:
            if b.get("state") == "Defeated":
                continue
            tag = f"skip->{b.get('tag_name')}" if b.get("tag_name") else "no skip tag"
            parts.append(
                f"{b.get('slot')}: {b.get('name')} ({b.get('key')}) target {int(b.get('chips') or 0)} "
                f"reward ${b.get('dollars')} state={b.get('state')} {tag} "
                f"debuff={b.get('debuff_desc') or 'none'}"
            )
        L.append("Blind options: " + " | ".join(parts))
    L.append(
        f"Money: ${st.get('dollars')}; hands_left {st.get('hands_left')}; discards_left {st.get('discards_left')}; "
        f"deck_remaining {st.get('deck_remaining')}/{st.get('deck_total')}; "
        f"jokers {len(st.get('jokers') or [])}/{st.get('joker_slots')}; "
        f"consumables {len(st.get('consumables') or [])}/{st.get('consumable_slots')}; "
        f"reroll_cost ${st.get('reroll_cost')}; free_rerolls {st.get('free_rerolls')}; skips_used {st.get('skips')}"
    )
    js = st.get("jokers") or []
    L.append("Jokers held: " + ("; ".join(entity_line(j) for j in js) if js else "none"))
    cs = st.get("consumables") or []
    L.append("Consumables: " + ("; ".join(entity_line(c) for c in cs) if cs else "none"))
    shop = st.get("shop") or {}
    if shop.get("cards"):
        L.append("Shop for sale: " + " ; ".join(entity_line(c, with_cost=True) for c in shop["cards"]))
    if shop.get("vouchers"):
        L.append("Shop vouchers: " + " ; ".join(entity_line(c, with_cost=True) for c in shop["vouchers"]))
    if shop.get("boosters"):
        L.append("Shop boosters: " + " ; ".join(entity_line(c, with_cost=True) for c in shop["boosters"]))
    pack = st.get("pack")
    if pack:
        # Format only names/cards if structure is known; otherwise short JSON-safe summary.
        L.append("Pack state: " + str(pack)[:800])
    last = st.get("last_score")
    if isinstance(last, dict):
        L.append(
            f"Last scored hand: {last.get('hand_type')} total {last.get('total')} "
            f"(chips {last.get('chips')} x mult {last.get('mult')})"
        )
    tags = st.get("tags") or []
    if tags:
        L.append("Tags: " + str(tags)[:300])
    return "\n".join(L)


def candidate_lines(actions: list[int], probs: np.ndarray, snap: dict, previews, *, show_probs: bool = False) -> list[str]:
    out = []
    for i, aid in enumerate(actions):
        try:
            desc = describe_action(int(aid), snap, previews)
            label = str(desc.get("label") or desc.get("description") or aid).replace("\n", " ").strip()
        except Exception:
            label = f"action {int(aid)}"
        if len(label) > 200:
            label = label[:197] + "..."
        suffix = f" (PRNT p={float(probs[aid]) * 100:.1f}%)" if show_probs else ""
        out.append(f"{chr(65 + i)}. {label}{suffix}")
    return out


def build_messages(summary: str, candidates: list[str]) -> list[dict[str, str]]:
    system = (
        "You are a Balatro macro-decision assistant. A strong trained tactical model handles "
        "which cards to play or discard. You only choose the next macro action from the candidates. "
        "The goal is to maximize the chance of winning this Blue Deck / Gold Stake run (beat Ante 8). "
        "Think about long-term scaling, economy/interest, boss blind preparation, and joker synergies. "
        "Avoid needless debt and weak early purchases unless they clearly improve survival. "
        "Skip is risky: it forfeits that blind's cash reward and the following shop, so only skip when "
        "the tag is clearly exceptional and the run is in good shape; generally select blinds early. "
        "Never choose a Boss blind skip (it is not legal anyway). "
        "IMPORTANT: Option A is the PRNT policy's top choice. You are a veto/reranker: keep A by "
        "default. Choose another option ONLY when A is clearly a strategic mistake; if unsure or the "
        "alternatives have much lower PRNT probability, answer A. Do not pick another letter just to be "
        "different, and do not decide based on letter position. "
        "Answer with exactly one uppercase letter only (A, B, C, D, or E)."
    )
    user = (
        "Choose the best candidate action for this state.\n\n"
        f"STATE\n{summary}\n\nCANDIDATES\n" + "\n".join(candidates) +
        "\n\nAnswer with only the letter of your chosen candidate."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def parse_choice(text: str, n: int) -> int | None:
    t = text.strip().upper()
    m = re.search(r"\b([A-E])\b", t)
    if m:
        idx = ord(m.group(1)) - 65
        if 0 <= idx < n:
            return idx
    # sometimes the model replies just "A" with punctuation removed; regex above covers it.
    return None


class QwenChooser:
    def __init__(self, model_dir: str):
        # The local Qwen model is complete; avoid transformers 5's optional
        # kernel auto-download, which wants Triton (unavailable on Windows).
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.tok = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_dir, local_files_only=True, dtype=torch.bfloat16, device_map="cuda",
            trust_remote_code=False, use_kernels=False,
        )
        self.model.eval()
        self.calls = 0
        self.elapsed = 0.0

    @torch.inference_mode()
    def choose(self, messages: list[dict[str, str]], n: int) -> int | None:
        t0 = time.time()
        prompt = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        enc = self.tok(prompt, return_tensors="pt", add_special_tokens=False).to(self.model.device)
        out = self.model.generate(
            **enc,
            max_new_tokens=3,
            do_sample=False,
            pad_token_id=self.tok.eos_token_id,
        )
        gen = out[0, enc["input_ids"].shape[1]:]
        txt = self.tok.decode(gen, skip_special_tokens=True)
        self.calls += 1
        self.elapsed += time.time() - t0
        return parse_choice(txt, n)

    @property
    def avg_latency(self) -> float:
        return self.elapsed / max(1, self.calls)


def evaluate(args) -> dict:
    sys.stdout.reconfigure(encoding="utf-8")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = load_prnt_model(args.checkpoint, args.weights, device)
    all_seeds = json.load(open(r"E:\model\runs\stage1-eval-final-latest-model.json", encoding="utf-8"))["seeds"]
    idxs = list(range(0, 500, args.every))[: args.limit]
    seeds = [all_seeds[i] for i in idxs]
    print(f"seeds={len(seeds)} every={args.every} llm={bool(args.llm)} topk={args.topk}", flush=True)

    chooser = None
    if args.llm:
        print("loading Qwen ...", flush=True)
        chooser = QwenChooser(args.llm_model_dir)
        print("Qwen loaded", flush=True)

    env = FastBalatroVecEnv(
        num_envs=1, back_keys=[args.back], stakes=[args.stake], num_threads=2,
        max_free_moves=6, auto_reset=False, max_steps=2500,
    )
    outcomes: list[bool] = []
    antes: list[float] = []
    rounds: list[float] = []
    per_game = []
    t0 = time.time()
    overrides_log = []
    invalid_responses = 0
    total_calls = 0
    total_overrides = 0
    macro_multi = 0
    macro_multi_by_phase: dict[str, int] = {}
    eligible_by_phase: dict[str, int] = {}

    with torch.inference_mode():
        for gi, seed in enumerate(seeds):
            b = env.reset(seeds=[seed])
            done = False
            steps = 0
            calls = 0
            overrides = 0
            invalid = 0
            while not done:
                g = torch.from_numpy(b.global_feats).to(device)
                tv = torch.from_numpy(b.tok_valid).to(device)
                tk = torch.from_numpy(b.tok_kind).to(device)
                tc = torch.from_numpy(b.tok_center).to(device)
                ts = torch.from_numpy(b.tok_slot).to(device)
                tf = torch.from_numpy(b.tok_feats).to(device)
                pr = torch.from_numpy(b.play_previews).to(device)
                mk = torch.from_numpy(b.action_mask).to(device)
                logits, _, _, _, _ = model(g, tv, tk, tc, ts, tf, pr, mk)
                probs = torch.softmax(logits[0].float(), dim=-1).cpu().numpy()
                mask = b.action_mask[0].astype(bool)
                probs = np.where(mask, probs, 0.0)
                legal = np.flatnonzero(mask)
                order = legal[np.argsort(-probs[legal])]
                top = order[: args.topk]
                chosen = int(top[0])

                if bool(b.is_macro[0]) and len(legal) >= 2:
                    macro_multi += 1
                    snap = json.loads(env.snapshot_env(0))
                    st = format_state(snap, b, step_count=steps, done=bool(b.terminated[0] or b.truncated[0]),
                                      won=False, last_played_cards=[])
                    phase = st.get("phase")
                    if phase in LLM_PHASES:
                        macro_multi_by_phase[phase] = macro_multi_by_phase.get(phase, 0) + 1
                        eligible = float(probs[top[0]]) < args.threshold
                        if eligible:
                            eligible_by_phase[phase] = eligible_by_phase.get(phase, 0) + 1
                        if args.llm and eligible:
                            # Only offer plausible candidates: top-1 always, others need >= min_prob.
                            llm_top = [int(top[0])] + [int(a) for a in top[1:] if probs[a] >= args.min_prob]
                            if len(llm_top) >= 2:
                                summary = state_summary(st, snap)
                                cands = candidate_lines(llm_top, probs, snap, b.play_previews[0],
                                                        show_probs=args.show_probs)
                                messages = build_messages(summary, cands)
                                ans = chooser.choose(messages, len(llm_top))
                                calls += 1
                                if ans is None:
                                    invalid += 1
                                    ans = 0
                                if ans != 0:
                                    chosen = int(llm_top[ans])
                                    overrides += 1
                                    if len(overrides_log) < 100:
                                        overrides_log.append({
                                            "seed": seed, "step": steps, "phase": phase,
                                            "chosen_label": cands[ans],
                                            "prnt_label": cands[0],
                                            "candidate_labels": cands,
                                        })
                b = env.step(np.array([chosen], dtype=np.int64))
                steps += 1
                done = bool((b.terminated | b.truncated)[0])

            won = bool(b.ep_won[0])
            ante = float(b.ep_ante[0])
            rounds_n = float(b.ep_rounds[0])
            outcomes.append(won)
            antes.append(ante)
            rounds.append(rounds_n)
            per_game.append({
                "seed": seed, "won": won, "ante": ante, "rounds": rounds_n, "steps": steps,
                "llm_calls": calls, "overrides": overrides, "invalid": invalid,
            })
            total_calls += calls
            total_overrides += overrides
            invalid_responses += invalid
            if (gi + 1) % 10 == 0 or gi + 1 == len(seeds):
                print(
                    f"[{gi+1}/{len(seeds)}] wins={sum(outcomes)}/{len(outcomes)} calls={total_calls} "
                    f"overrides={total_overrides} invalid={invalid_responses} elapsed={time.time()-t0:.1f}s",
                    flush=True,
                )

    wins = sum(outcomes)
    out = {
        "mode": "qwen_l1_rerank" if args.llm else "prnt_greedy_baseline",
        "checkpoint": args.checkpoint, "weights": args.weights, "back": args.back, "stake": args.stake,
        "limit": len(seeds), "every": args.every, "seed_indices": idxs, "seeds": seeds,
        "topk": args.topk, "llm_model": args.llm_model_dir if args.llm else None,
        "wins": wins, "n": len(outcomes), "win_rate": wins / len(outcomes),
        "mean_ante": float(np.mean(antes)), "mean_rounds": float(np.mean(rounds)),
        "outcomes": outcomes, "ante": antes, "rounds": rounds,
        "total_llm_calls": total_calls, "total_overrides": total_overrides,
        "invalid_responses": invalid_responses,
        "macro_multi": macro_multi, "macro_multi_by_phase": macro_multi_by_phase,
        "eligible_by_phase": eligible_by_phase,
        "avg_llm_latency_s": chooser.avg_latency if chooser else None,
        "elapsed_s": time.time() - t0,
        "per_game": per_game, "override_examples": overrides_log,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print("RESULT", {k: out[k] for k in ("mode", "wins", "n", "win_rate", "mean_ante", "mean_rounds",
           "total_llm_calls", "total_overrides", "invalid_responses", "avg_llm_latency_s", "elapsed_s")})
    print("saved", args.out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", default=r"E:\model\PRNT\runs\stage4\best.pt")
    ap.add_argument("--weights", choices=["ema", "model"], default="ema")
    ap.add_argument("--back", default="b_blue")
    ap.add_argument("--stake", type=int, default=8)
    ap.add_argument("--every", type=int, default=5, help="seed stride in the first 500 FINAL seeds")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--topk", type=int, default=5)
    ap.add_argument("--threshold", type=float, default=0.98,
                    help="only let the LLM see a macro state when PRNT top-1 probability is below this")
    ap.add_argument("--min-prob", type=float, default=0.02,
                    help="do not offer non-top-1 candidates below this PRNT probability")
    ap.add_argument("--show-probs", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--llm", action="store_true")
    ap.add_argument("--llm-model-dir", default=r"E:\model\models\Qwen2.5-1.5B-Instruct")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    evaluate(args)


if __name__ == "__main__":
    main()

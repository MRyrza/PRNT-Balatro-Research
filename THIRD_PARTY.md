# Third-party notices

This repository is an unofficial record of experiments built around several third-party projects. None of the upstream authors endorse or are responsible for this repository.

- **PRNT** — https://github.com/njiedev/PRNT — MIT License, Copyright (c) 2026 njiedev. The upstream license is included at [`LICENSES/PRNT-MIT.txt`](LICENSES/PRNT-MIT.txt). This repository does not redistribute the PRNT source tree; clone it at commit `e10c2ecf71afa73ca3dd684003cd813249d881de` (short `e10c2ec`) to reproduce. Some helper scripts in `tools/` were written for the experiments and call into that checkout.
- **jackdaw / jackdaw-balatro** — https://github.com/TylerFlar/jackdaw-balatro — MIT (used through PRNT; not redistributed here).
- **BalatroBot** — https://github.com/latent-to/balatrobot — used for the live client bridge; not redistributed here. One small local compatibility patch to its `start.lua` is kept as `tools/patches/balatrobot-start.lua.orig` plus notes in `execution-report.md`.
- **Balatro** — official game by LocalThunk; not redistributed here.
- **WalterSumbon/balatro-ai** — https://github.com/WalterSumbon/balatro-ai — reviewed as external work; it had no repository license at the time of review and is not included here.
- **Qwen2.5-1.5B-Instruct** — https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct — only used offline for the L1 pilot; model weights are not included here. See the model card for its license.
- **π₁ (Physical Intelligence)** — referenced only as the conceptual inspiration for the task-level / action-level split; no π₁ code or weights are included.

The reports, evaluation JSONs (under `runs/`), and self-written scripts are provided as research documentation without warranty. If you reuse substantial portions, please cite the upstream projects above and this repository.

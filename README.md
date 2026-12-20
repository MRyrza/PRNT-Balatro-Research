# PRNT Balatro Research：从 Red/White 到 Blue/Gold 的自对弈实验

本仓库记录一套**独立、非官方**的 Balatro 自对弈强化学习实验：基于 [njiedev/PRNT](https://github.com/njiedev/PRNT)（commit `e10c2ec`，MIT）在本地 RTX 5080 上训练与评测，并记录 Blue Deck × Gold Stake 专训、直播、Qwen 小模型宏观重排（L1）和 WalterSumbon 模型调研。

> 不是 PRNT 官方仓库；实验只使用 PRNT 自训，**没有使用 AnteZero**。
> 详细过程、环境坑位、直播链路和逐日记录见 [execution-report.md](execution-report.md)。
> 模型 checkpoint 以 [GitHub Release v1.0.0](https://github.com/MRyrza/PRNT-Balatro-Research/releases/tag/v1.0.0) 资产发布；文件映射与 SHA-256 见 [WEIGHTS.md](WEIGHTS.md)。

## 主要结果

### 阶段 1–4 训练（PRNT 默认评测口径）

- 阶段 1：`b_red` + stake 1，20,054,016 环境步；FINAL-3000 Red/White：`latest.pt` raw **55.00%**（1650/3000，95% CI 53.21–56.77），`best.pt` EMA 48.17%，均匀随机策略 0/3000。
- 阶段 2–4 的正式评测是 **15 副牌组 × 白注 100 局 + 金注 200 局**（白 1500 局、金 3000 局）：

| 阶段 | 全局步数 | latest raw 白 / 金 | best EMA 白 / 金 |
|---|---:|---:|---:|
| 阶段 2 | 34,537,472 | 61.67% / 0.80% | 64.27% / 0.60% |
| 阶段 3 | 64,552,960 | 71.20% / 2.03% | 70.53% / 1.77% |
| 阶段 4 | 150,011,904 | **78.53% / 7.63%** | **79.67% / 7.97%** |

阶段 4 金注分牌组（latest raw，n=200/牌组）：Blue 17.0%、Yellow 12.5%、Ghost 12.5%、Zodiac 11.0%、Green 10.5%，其余见 [stage4-results.md](stage4-results.md)。Blue 是阶段 4 金注最强的牌组；`best.pt`（step 149,422,080，EMA）的 Blue 金注为 20.5%（41/200）。

### Blue Deck × Gold Stake 单牌组专训（12-20）

从阶段 4 `best.pt` 续训，只训练 `b_blue` + stake 8，到 **175,046,656 步**（update 2671，约 50 分钟）。同一批 FINAL-3000 前 500 个 Blue/Gold 种子上：

| 检查点 | 权重 | 胜/500 | 胜率 | 平均最高底注 |
|---|---:|---:|---:|---:|
| 阶段 4 `best.pt`（基线） | EMA | 82 | 16.40% | 5.86 |
| `blue_gold1/best.pt` | EMA | 71 | 14.20% | 5.74 |
| `blue_gold1/latest.pt` | EMA | 84 | **16.80%** | 6.03 |
| `blue_gold1/latest.pt` | raw | 82 | 16.40% | 5.89 |

配对对比（阶段 4 best vs 专训 latest EMA）：都赢 52，仅基线赢 30，仅专训赢 32，**二项检验 p≈0.90，无显著差异**。结论：本轮专训没有可信提升，直播继续用阶段 4 best EMA。详见 [bluegold-day2-results.md](bluegold-day2-results.md)。

### Qwen L1：小模型对 PRNT 宏观动作的 top-K 重排

按 π₁ 的分层思路做了一个最小可行原型：只在 `blind_select` / `shop` 阶段，让 **Qwen2.5-1.5B-Instruct** 从 PRNT 的 top-5 合法动作中选一个；手牌操作仍由 PRNT 执行；仅用公开状态；不合法/解析失败回退 PRNT；PRNT top-1 概率 <0.90 且候选概率 ≥0.15 才触发。

100 个固定 FINAL 种子（前 500 中每 5 个取 1 个）：

| 策略 | 胜/100 | LLM 调用 | 覆写 |
|---|---:|---:|---:|
| 纯 PRNT 基线 | 15 | 0 | 0 |
| L1 v1：普通提示 | 13 | 1748 | 1375 |
| L1 v2：加强“默认 A / 仅在 A 明显错误时改” | **15** | 1799 | 286 |

v2 与基线配对：都赢 14、仅基线赢 1、仅 LLM 赢 1。**没有提升**。关键问题：Qwen 1.5B 有强位置偏置，v1 的第一批 100 次覆写中 96 次选 B；v2 所有覆写也都是 B。延迟不是瓶颈（约 0.053 秒/次），策略质量才是。详见 [qwen-l1-pilot.md](qwen-l1-pilot.md)。

### WalterSumbon / balatro-ai 调研

- 仓库没有公开“80% 实测胜率”；“80%”最可能来自**未校准的 win-probability 预测头**。
- 旧版 README 曾报 Red Deck White 96.88% / Gold 62.11%（update 11800，训练环境评测，无种子/评测脚本），v0.3.0 后删除；当前 v0.3.1（U33550 BF16 EMA）没有可核实的公开实测胜率。
- 没有训练/评测代码或 held-out seeds；权重是不同 jackdaw pin + 补丁的观测/动作空间，无法直接接入 PRNT。
- 其 open issue #1 指出出牌估分可能泄漏背面手牌；PRNT 的 `preview.rs` 已使用 `RollBound::Low/High` 并额外屏蔽暗牌，更严格。
- 可执行的借鉴“单牌组专训 + EMA”本次已尝试且无显著提升；未直接使用其权重。详见 [balatro-ai-review.md](balatro-ai-review.md)。

### MCTS / 测试时搜索

PRNT 自带的 [search.py](https://github.com/njiedev/PRNT/blob/main/src/prnt/search.py) 已实现一个 leak-free 的 Determinized W-World PIMC / boss search 实验（top-K 动作、K×W 世界、greedy rollout）；其 README 明确写“Experiment that didn't help (off by default)”。本次没有重新跑 MCTS 实验；后续可作为小规模固定种子 A/B 的方向，而不是当前主线。

### 官方客户端直播（仅展示，不计入评测）

- 使用 PRNT `live_steam` + BalatroBot + 官方 Balatro 客户端 + B 站直播姬；OBS 只做本地合成与投影，不负责推流。
- 12-19：1 胜 / 46 负 / 1 中断（唯一胜局 Ghost Deck `F3IGY9RK`，Ante 9 / Round 30，604,644 分）。
- 12-20 Blue Gold：0 胜 / 13 负 / 0 中断；最深 `4TTFX682` 到 Ante 8 / R26，266,257 / 300,000（差 33,743 分）。
- 直播战绩仅作角标，不混入模型评测。详见 [execution-report.md](execution-report.md) 及 `runs/`、`logs/`。

## 仓库结构

| 路径 | 内容 |
|---|---|
| 根目录 `*.md` | 各阶段报告、直播记录、失败分析、WalterSumbon 调研、Qwen L1 报告 |
| `runs/` | 评估结果 JSON（逐种子 outcomes、n/wins/win_rate/CI/mean_ante 等）；**不含模型权重** |
| `tools/` | 训练/评测/直播/分析辅助脚本（实验时实际版本；部分路径硬编码为实验机 `E:\model`） |
| `logs/` | 训练日志、评估日志、直播日志、命令记录（含 `stage5-command.txt`，**未执行**） |
| `stream/` | overlay HTML/server/config、直播战绩、OBS 场景截图；不含录屏 |
| `PRNT/runs/*/{config.json,metrics.jsonl}` | 各阶段/Blue Gold 配置与训练指标；仅小文本 |
| `LICENSES/` | 上游 PRNT 的 MIT 许可与第三方说明 |
| [WEIGHTS.md](WEIGHTS.md) | 模型 checkpoint 的 Release 资产清单、原路径映射与 SHA-256 |

**模型权重**：不放进 Git 树，而是作为 [GitHub Release v1.0.0](https://github.com/MRyrza/PRNT-Balatro-Research/releases/tag/v1.0.0) 的 11 个资产发布（共约 614.9 MB）：stage1–4 的 `best.pt`/`latest.pt`、`blue_gold1` 的 `best.pt`/`latest.pt`，以及早期 `demo-ckpt-10.49M.pt`。文件映射与 SHA-256 见 [WEIGHTS.md](WEIGHTS.md)。

**未包含**（体积/隐私原因）：

- 完整 PRNT 源码仓库（用 `git clone https://github.com/njiedev/PRNT.git && git checkout e10c2ec` 获取）；
- `.venv`、Rust `target/`、Qwen2.5-1.5B 模型文件、第三方 `refs/balatro-ai` clone、录屏与个人存档。

> 文档中若有指向 `PRNT/runs/*/latest.pt` 等权重的链接，原路径文件不在 Git 树中；请从 [Release v1.0.0](https://github.com/MRyrza/PRNT-Balatro-Research/releases/tag/v1.0.0) 下载对应资产（映射见 [WEIGHTS.md](WEIGHTS.md)）。如需完整复现，可按 [execution-report.md](execution-report.md) 的命令在本机重新训练。

## 评估口径与注意事项

- **种子集合**：阶段 1 为 `FINAL-3000`（3000 个 held-out 种子，Red/White）；阶段 2–4 为 `FINAL-3000` 的 15 牌组 × 白注 100 + 金注 200；Blue Gold 专训为 `FINAL-3000` **前 500 个**种子（与阶段 4 矩阵的 200 个 Blue Gold 种子不是同一子集；所以基线数值 16.40% 与矩阵中的 20.5% 不能直接比较）。
- **权重选择**：`latest.pt` 的 raw `model` 权重用于“最新”主结果；`best.pt` 是训练中按 DEV 选出的，表中用 EMA 权重。阶段 1 的 `best.pt` 是 update 200 的 DEV checkpoint，并非最终最佳；阶段 4 `best.pt` 是 update 2280（step 149,422,080）。
- **直播战绩**是真实官方客户端对局，但样本小、种子来自去重种子池且仅直播角标展示，**不应当作模型胜率评测**。官方客户端与模拟器也出现过单局路径差异（见 [execution-report.md](execution-report.md)）。
- **WalterSumbon** 的旧数字无法验证，不能当作强基线；本仓库没有采用其权重或训练方法作为主模型。 
- 本仓库是研究记录，不是 PRNT 官方发布；代码/数据按“现状”提供，供复现与核查。第三方组件遵循各自许可（PRNT MIT，jackdaw MIT 等，见 `LICENSES/`）。

## 环境与复现（摘要）

- GPU：RTX 5080 16 GB（CUDA 13.0 / torch 2.14.1+cu130）；CPU Ryzen 9 9950X3D；Python 3.12；Rust + jackdaw 0.3.2。
- `PRNT`：`e10c2ecf71afa73ca3dd684003cd813249d881de`（本地 `E:\model\PRNT`，MIT）。
- **不要用 `uv run` / `uv sync`**：仓库 `uv.lock` 的 torch 2.15.0 是 CPU 版，会覆盖 CUDA torch。应显式使用 `.venv\Scripts\python.exe`；完整安装/命令见 [execution-report.md](execution-report.md)、`logs/stage*-command.txt`、`logs/blue_gold1-command.txt`。
- 官方客户端：Balatro 1.0.1o + Lovely 0.10.0 + Steamodded 26.1002.0 + BalatroBot 1.5.1；直播用全解锁 profile 2、4× 速度、`--audio`。
- 训练/评测/直播脚本见 `tools/`；评估命令与输出路径见各阶段报告和 `logs/`。

## 相关链接

- 上游项目：[njiedev/PRNT](https://github.com/njiedev/PRNT) · [TylerFlar/jackdaw-balatro](https://github.com/TylerFlar/jackdaw-balatro)
- 调研对象：[WalterSumbon/balatro-ai](https://github.com/WalterSumbon/balatro-ai)（调研见 [balatro-ai-review.md](balatro-ai-review.md)）
- π₁ 参考：[量子位报道：PI 发布 π₁](https://www.qbitai.com/2026/12/517636.html)；本仓库只做 L1 外部重排原型，不是 π₁ 复现。

## 目录（报告）

- [execution-report.md](execution-report.md) — 全程执行记录、环境、命令、直播链路、修复过程
- [stage2-results.md](stage2-results.md) / [stage3-results.md](stage3-results.md) / [stage4-results.md](stage4-results.md)
- [bluegold-day2-results.md](bluegold-day2-results.md) — Blue Gold 专训与直播
- [qwen-l1-pilot.md](qwen-l1-pilot.md) — Qwen L1 宏观重排原型
- [gold-failure-analysis.md](gold-failure-analysis.md) — 金注失败案例统计
- [balatro-ai-review.md](balatro-ai-review.md) — WalterSumbon 调研
- [balatro-training-livestream-roadmap.md](balatro-training-livestream-roadmap.md) / [daybreak-cr-research-report.md](daybreak-cr-research-report.md) — 早期规划与调研

---

*Repository prepared 2026-12-20 from the local experiment workspace `E:\model`. 详细数值与原始 evidence 以 `runs/` JSON、`logs/` 与各报告为准。*

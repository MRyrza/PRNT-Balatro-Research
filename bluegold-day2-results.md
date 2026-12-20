# 2026-12-20 Blue Deck × 金注专训、直播与 WalterSumbon 借鉴评估

## 0. 结论摘要

- **专训完成**：从阶段 4 `best.pt`（step 149,422,080）继续，仅 `b_blue + stake 8`，目标 175M；**10:13:52 完成，step 175,046,656**（update 2671），耗时 50 分 04 秒。
- **专训没有带来可信提升**：同一批 FINAL-3000 前 500 个 Blue/Gold 种子上，阶段 4 `best.pt` EMA 82/500 = **16.40%**；专训 `latest.pt` EMA 84/500 = **16.80%**（+0.4pp，95% CI 重叠，配对检验 p≈0.90）。`best.pt` EMA 反而 71/500 = 14.20%。结论：**不应把专训模型替换到直播主用位置**，直播继续用阶段 4 `best.pt` EMA。
- 直播已按“Blue Deck / 金注 / 4× / 音频开启”重开；OBS 投影、角标、战绩统计均已恢复；用户侧直播姬在 09:23 打开。截至 10:16 今日战绩 **0 胜 / 7 负 / 0 中断**；最深一局 `4TTFX682` 到 **Ante 8 / Round 26，266,257 / 300,000**，差 33,743 分。
- WalterSumbon 的借鉴评估：没有找到可低风险直接移植的优化。其“低随机结果计分预览”我们 PRNT 已经有且更严格（`RollBound::Low/High` + 遮蔽暗牌）；其 6.08M/6 层架构、胜率头和不同引擎权重不能直接迁移；训练代码未公开；当前版本也没有公开的实测胜率。唯一已尝试的“单牌组专训”没有效果。

## 1. Blue Deck × 金注专训

- 开始：2026-12-20 09:23:48；完成：10:13:52；50m04s
- 起点：`PRNT/runs/stage4/best.pt`（step 149,422,080 / update 2280，阶段 4 EMA 最优）
- 终点：`PRNT/runs/blue_gold1/latest.pt`（step 175,046,656 / update 2671）
- 训练设置：`--backs b_blue --stakes 8 --total-steps 175000000 --lr-muon 1.25e-4 --lr-adam 6.25e-5 --ent-tac 0.0015 --ent-mac 0.0015 --eval-stake 8 --eval-every 20 --eval-seeds 64 --lr-plateau-patience 10 --lr-min-scale .25`；其余是标准 512 env / 16 threads / 128 rollout / 4-layer d256。
- 训练期 Blue/Gold DEV-500（64 seeds，EMA）：
  - 最高 **20.31%（13/64）**（update 2340，`best.pt` 停在 step 153,354,240）
  - 后续回落：12.50 → 9.38 → 7.81 → 9.38 → 12.50 → 14.06 → 10.94 → 12.50 → 14.06 → 最终 12.50%（n=64，噪声很大）
  - 训练窗口内 train win rate 约 13–15%（Blue/Gold 训练分布，非 held-out）

### 正式评测对比（同一 FINAL-3000 前 500 个 Blue / Gold 种子；每 checkpoint 500 局）

| 检查点 | 权重 | 胜局 / 500 | 胜率（95% CI） | 平均最高底注 |
|---|---|---:|---:|---:|
| 阶段 4 `best.pt`（基线） | EMA | 82 | **16.40%** (13.41–19.90) | 5.86 |
| `blue_gold1/best.pt` | EMA | 71 | 14.20% (11.41–17.53) | 5.74 |
| `blue_gold1/latest.pt` | EMA | 84 | **16.80%** (13.78–20.33) | 6.03 |
| `blue_gold1/latest.pt` | raw | 82 | 16.40% (13.41–19.90) | 5.89 |

- 配对对比（阶段 4 best EMA vs 专训 latest EMA）：两者都赢 52 局，仅基线赢 30 局，仅专训赢 32 局，都输 386 局；**二项检验 p≈0.90，无显著差异**。
- 注意：阶段 4 矩阵评测里 Blue Gold 为 `best` EMA 20.5%（41/200）；本次用的是 FINAL 前 500 种子，基线为 16.4%。不同种子子集绝对值有差异，但上面四行同种子对比是公平的。
- 结论：**25.6M 步的单牌组金注专训没有学出可泛化的增量**，很可能只是 DEV-64 的采样噪声 + 轻微过拟合；不建议用专训 latest 换掉直播的 stage4 best EMA。输出：`runs/bluegold-eval500-*.json`，日志 `logs/bluegold-eval500-*.log`。

## 2. 今日直播（进行中）

- 09:23:10 用户打开直播姬；我们恢复：
  - OBS（profile/collection：BalatroAI），投影窗口 `投影 - 输出`（1600×900 客户区；直播姬源 `窗口捕捉 3` 仍绑定它）
  - overlay server（:8771）+ PRNT dashboard（:8770）
  - BalatroBot（--audio --gamespeed 4，游戏全解锁 profile 2）；OBS 投影 + 直播姬
  - 直播角标：`Blue Deck × 金注 · 阶段 4 best EMA 直播中`，并显示“专训 500 局：16.8% vs 基线 16.4%（无显著提升）”；战绩角标已重置，新增“前批金注轮换：1胜/46负/1中断”。
- 直播使用 **阶段 4 `best.pt` EMA**（不是专训模型——因为它没显著提升）。自动每批 4 个不同种子，使用 `run_live_forever.ps1` + `pick_live_seeds.py` 生成全新种子。
- 今日 Blue 金注战绩（截至 10:16）：**0 胜 / 7 负 / 0 中断**；局数与结果：
  - MZVP6HKE：Ante 2 / R5，678 分
  - **4TTFX682：Ante 8 / R26，266,257 / 300,000，323 步 890.7 秒**（差 33,743 分）
  - 79B72TXP：Ante 5 / R14，27,414
  - VIZESNZ2：Ante 7 / R21，196,683
  - 53LV9299：Ante 1 / R2，435
  - YC5BPM9X：Ante 4 / R15，17,411
  - EC2VE7LL：Ante 6 / R17，64,958
  - 第 8 局 `BQNFX1D5` 进行中（10:16 处于 Ante 1）。
- 昨天最终直播记录归档：`stream/live_record-20261219.json`（1胜/46负/1中断）；今天的记录在 `stream/live_record.json`；10:16 左右的最新画面见 `stream/obs-bluegold-after-training.png`。

## 3. 能否借鉴 WalterSumbon 的模型优化？

已读其 repo（clone `E:\model\refs\balatro-ai`，见 [balatro-ai-review.md](./balatro-ai-review.md)）：

1. **“最低随机结果预览”**：PRNT 的 `crates/balatro-fast/src/preview.rs` 已明确是 leak-free，使用 `RollBound::Low/High`，并对背面手牌不估分/把背面持牌移出得分；Walter 的 v0.3.1 反而被开放 issue #1 指出预览会泄漏暗牌身份。**没有可借鉴的增量；我们这边更严格。**
2. **架构**：BalatroV4PointerNet 6.08M 参数、6 层、指针/分阶段自回归 + 128-bin 价值 + 胜率头；PRNT 是 4.43M、4 层 Entity Transformer + 两个分布价值头。要把结构升级到 6 层需要**从头重训**（当前 checkpoint 不兼容），不是今天可低风险完成的。
3. **胜率头**：它输出的是 `win_probability` 预测，README 明确说**校准未评测**；“80%”最可能是这个预测值，而仓库没有实测胜率（旧版曾报 Red Deck White 96.88% / Gold 62.11% at update 11800，新版删了）。不能作为监督信号/奖励直接采用。
4. **训练代码/数据/评测**：仓库没有训练代码、评测 harness、held-out seeds 或日志；权重是不同 Jackdaw pin + patch 的观测/动作空间，不能加载进 PRNT。**没法蒸馏或直接复用**。
5. **唯一可借鉴且已执行**：单牌组专训 + BF16 EMA 框架（这次 `blue_gold1`），但在 Blue/Gold 上**没有显著提升**。因此当前结论是：**不基于 WalterSumbon 做进一步改动**；先把时间花在证据更多的方案上。

### 建议的下一步（供决定）

1. **继续原路线阶段 5**（全 15 牌组 × 赌注 6,7,8，150M → 250M，全牌组金注验证）：这是已验证能从 71%→79% 白 / 2%→7.6% 金的路线；Blue 是其中最强牌组，整体变强通常也会抬高 Blue。
2. 若坚持专训：改为**混合数据**（Blue/Gold + 全牌组金注 replay）并把 LR 降到 `6.25e-5 / 3.125e-5`，先看 10M–20M 步的小规模 A/B，再决定是否扩量。
3. MCTS/PIMC 搜索：PRNT 自带的 W-world boss search 作者说“didn't help”；可以留作后续研究，先在小规模固定种子 A/B 上验证，不适合现在堆时间。
4. 若要进一步评估 WalterSumbon：在隔离 venv 构建其引擎，独立复测 512 局，并先解决暗牌泄漏问题；这属于独立项目，不影响今天的 PRNT 直播。

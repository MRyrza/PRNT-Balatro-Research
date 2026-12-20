# 阶段 3 训练与评测结果（高赌注 6/7/8，目标 64.5M 步）

- 完成时间：2026-12-19 19:21:15（+08:00）
- 训练起点：阶段 2 `best.pt`（**step 28,835,840 / update 440**）— 比 README 的推荐接续点 `stage2/latest.pt`（34.5M）早约 5.7M 步，属于轻微偏离；目标仍是 64.5M
- 训练终点：`runs/stage3/latest.pt`，**global step 64,552,960**，update 985
- 实际更新：545 次（update 441→985）；耗时约 79 分钟（18:02:14→19:21:15）
- 日志：[stage3-train.log](./logs/stage3-train.log)｜命令：[stage3-command.txt](./logs/stage3-command.txt)｜配置：[config.json](./PRNT/runs/stage3/config.json)
- 设置：`--backs all --stakes 6,7,8,8 --total-steps 64,500,000 --num-envs 512 --num-threads 16 --rollout-steps 128 --ppo-epochs 1 --minibatch-size 4096 --microbatch-size 1024 --d-model 256 --n-layers 4 --lr-muon 3e-4 --lr-adam 1.5e-4 --ent-tac 0.0015 --ent-mac 0.0015`；仍省略 `--compile`

## 固定种子矩阵评测（`--split final`）

**协议**：15 副牌 × 100 个白注种子 + 15 副牌 × 200 个金注种子；greedy、batch 256。下表三阶段使用**同一矩阵协议**（但白注/金注种子子集彼此不同，不能和单牌组 3000 局的 55% 直接混比）。

| 模型 | 白注（15 牌组，n=1500） | 金注（15 牌组，n=3000） | 平均最高底注 白/金 |
|---|---:|---:|---:|
| 阶段 1 latest raw | 59.40% (891) | 0.27% (8) | 7.79 / 3.62 |
| 阶段 2 latest raw | 61.67% (925) | 0.80% (24) | 7.90 / 4.11 |
| **阶段 3 latest raw** | **71.20% (1068)** | **2.03% (61)** | **8.21 / 4.62** |
| **阶段 3 best EMA**（step 58.98M） | **70.53% (1058)** | 1.77% (53) | 8.20 / 4.61 |

- 阶段 3 `latest.pt` 的 raw model 是整体最优（白注 +9.5 个百分点 vs 阶段 2，金注 2.5×）；`best.pt` 停在 step 58,982,400 / update 900（同最高 DEV 4.6875% 但平均底注更高的一次）。
- 输出 JSON：`runs/stage3-eval-matrix-final-latest-model.json`、`runs/stage3-eval-matrix-final-best-ema.json`；日志：`logs/stage3-eval-matrix-final-latest-model.log`、`logs/stage3-eval-matrix-final-best-ema.log`。

### 白注分牌组（100 seeds/deck；stage3 latest raw）

Zodiac **84%**、Blue **83%**、Yellow **82%**、Green **80%**、Ghost **80%**、Abandoned 77%、Nebula 75%、Magic 74%、Erratic 72%、Anaglyph 70%、Red 69%、Checkered 69%、Plasma 52%、Black 51%、Painted 50%。

- 阶段 3 `best` EMA 的白注最高：Blue **85%**、Zodiac 81%、Magic 80%、Green 77%、Yellow 76%。

### 金注分牌组（200 seeds/deck；stage3 latest raw）

| 排名 | 牌组 | 胜率 | 平均最高底注 |
|---:|---|---:|---:|
| 1 | **Blue** | **7.0% (14/200)** | 5.34 |
| 2 | Yellow | 4.0% (8/200) | 5.14 |
| 3 | Green | 3.0% (6/200) | 5.13 |
| 4 | Nebula / Ghost / Zodiac | 2.5% 各 | ~4.4–5.0 |
| 7 | Red | 2.0% (4/200) | 4.61 |

- **Blue Deck 是当前双料最高胜率牌组**（金注 7.0%、白注 83%）；直播已切换到 **Blue Deck + 金注 + 阶段 3 `latest.pt` raw（`--no-ema`）**。
- `best` EMA 金注最高：Blue / Yellow 各 4.0%，Nebula / Ghost / Zodiac 各 3.0% — 仍以 Blue 为最稳选择。
- 阶段 3 已把金注从 0.80% 提升到 2.03%（全 15 牌组），离作者全六阶段（白 92.9% / 金 17.7%）仍很远，因此继续阶段 4。

## 直播（仅角标展示，不计入评测）

- **白注（阶段 2 best EMA）**：3 胜 / 0 负 / 1 中断（*QB8AV6KR、66EA6U43、XYM1DI7X* 胜，ULELDIWS 在第 290 步因卡牌身份匹配差异中断）。
- **金注 Red（阶段 3 latest EMA，4×，音频开启）**：8 负 / 0 胜（UKB45SHY、PXA29DHP、Z9CK4JSX、9RKJCD3J、R7YFQN1V、7PR9ZGGP、TC6VIUIG、RWVBDZLI）。这是“直播战绩 · 金注”角标的连续统计，**仅用于直播**。
- 18:56 起切换金注时，角标新增“直播战绩 / 当前连胜·连败”两行；任务要求“打完一局更新角标”，中途发现 PowerShell 写入带 BOM 导致 overlay 解析失败，已改为 `utf-8-sig` 容错 + 无 BOM 写入，并在金注 2 负后截图验证角标显示 0 胜 / 2 负、2 连败（[obs-gold-record-live.png](./stream/obs-gold-record-live.png)）。
- 每次一局结束，`tools/run_live_seed_queue.ps1` 从该局日志识别 WIN / GAME OVER / DivergenceError 并更新 `stream/live_record.json`；**只供直播角标，不进入训练或评测统计**。种子每局从队列显式指定，避免重复。

## 阶段 4（进行中）

- 启动：2026-12-19 19:24:5x；从 `stage3/latest.pt`（64.55M）接续，`--total-steps 150000000`
- 混合：`--backs all --stakes 6,7,8,8`；`--eval-all-decks --eval-stake 8 --lr-plateau-patience 10 --lr-min-scale 0.25`；`--lr-muon 2.5e-4 --lr-adam 1.25e-4 --ent-tac 0.0015 --ent-mac 0.0015`
- 命令：[stage4-command.txt](./logs/stage4-command.txt)；日志：[stage4-train.log](./logs/stage4-train.log)；run dir：`PRNT/runs/stage4`
- 备注：阶段 3 从 `stage2/best.pt` 起步的偏离已记录；阶段 4 按 README 从上一段 `latest.pt` 接续。

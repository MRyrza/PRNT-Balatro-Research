# 阶段 2 训练与评测结果（全 15 副牌 × 8 赌注）

- 完成时间：2026-12-19 17:53:30（+08:00）
- 训练起点：阶段 1 `best.pt`（global step 13,107,200，update 200）
- 训练终点：`runs/stage2/latest.pt`，**global step 34,537,472**，update 527
- 实际更新：327 次（update 201→527）；`best.pt` 停在 **step 28,835,840 / update 440**
- 日志：[stage2-train.log](./logs/stage2-train.log)｜命令：[stage2-command.txt](./logs/stage2-command.txt)｜配置：[config.json](./PRNT/runs/stage2/config.json)

## 训练设置（按 PRNT README 的 Stage 2）

- `--backs all --stakes all`：15 副牌 × 8 档赌注混合采样
- 起点：`--resume runs/stage1/best.pt`
- `--total-steps 34,500,000 --num-envs 512 --num-threads 16 --rollout-steps 128 --ppo-epochs 1 --minibatch-size 4096 --microbatch-size 1024 --d-model 256 --n-layers 4`
- `--lr-muon 5e-4 --lr-adam 2.5e-4 --ent-tac 0.002 --ent-mac 0.002`；仍省略 `--compile`（无 Windows Triton）
- 训练期间设备：RTX 5080；同时有 CPU 推理的 live 对战和 OBS 合成，sps 约 6.5–8k

## 固定种子评测（`scripts/eval_matrix.py --split final`）

**协议**：FINAL-3000 种子集；15 副牌各 **100** 个白注种子（1500 局） + 15 副牌各 **200** 个金注种子（3000 局）；greedy、batch 256。与阶段 1 的 Red/White 3000 种子主评测不是同一子集（这里是 100 种子/牌组），只看同一矩阵下的相对变化。

| 模型 | 白注（15 牌组） | 金注（15 牌组） | 平均最高底注（白/金） |
|---|---:|---:|---:|
| 阶段 1 `latest.pt` raw（基线） | 891/1500 = **59.40%** | 8/3000 = **0.27%** | 7.79 / 3.62 |
| **阶段 2 `latest.pt` raw** | **925/1500 = 61.67%** | **24/3000 = 0.80%** | 7.90 / 4.11 |
| **阶段 2 `best.pt` EMA**（step 28.84M） | **964/1500 = 64.27%** | 18/3000 = 0.60% | 7.90 / 4.07 |

输出文件：
- 基线：`runs/stage1-eval-matrix-final-latest-model.json`
- 阶段 2 latest raw：`runs/stage2-eval-matrix-final-latest-model.json`
- 阶段 2 best EMA：`runs/stage2-eval-matrix-final-best-ema.json`
- 日志：`logs/stage1-eval-matrix-final-latest-model.log`、`logs/stage2-eval-matrix-final-latest-model.log`、`logs/stage2-eval-matrix-final-best-ema.log`

### 白注分牌组（100 seeds/deck）

| 牌组 | 阶段 1 latest raw | 阶段 2 latest raw | 阶段 2 best EMA |
|---|---:|---:|---:|
| Red | 61% | 62% | 67% |
| Blue | 74% | 79% | 78% |
| Yellow | 69% | 67% | 64% |
| Green | 70% | 70% | 71% |
| Black | 47% | 54% | 55% |
| Magic | 57% | 64% | 66% |
| Nebula | 67% | 70% | 69% |
| Ghost | 65% | 73% | 70% |
| Abandoned | 60% | 58% | 66% |
| Checkered | 53% | 62% | 64% |
| Zodiac | 71% | 69% | 76% |
| Painted | 39% | 41% | 42% |
| Anaglyph | 58% | 63% | 61% |
| Plasma | 37% | 40% | 45% |
| Erratic | 63% | 53% | 70% |

### 金注亮点（200 seeds/deck）

- 阶段 1 基线：只有 Blue 1.0%、Yellow 1.0%、Green 1.5%、Checkered 0.5% 等，总计 8/3000 = 0.27%。
- 阶段 2 latest raw：24/3000 = 0.80%；Green 2.5%，Nebula 2.0%，Zodiac 2.0%，Blue/Yellow/Magic 各 1.0%，多数牌组 ≤1%。
- 阶段 2 best EMA：18/3000 = 0.60%；Yellow/Green/Zodiac 各 1.5%，Nebula 1.0%，Red/Blue/Magic/Ghost/Abandoned/Checkered/Anaglyph 各 0.5%，其余 0。不同 checkpoint 差异很小，属于少量胜局计数噪声。
- **距离作者全六阶段（311M 步）的 15 牌组白注 92.9%、金注 17.7% 仍很远。** 当前只完成到 Stage 2（34.5M），Stage 3（高赌注 6/7/8，目标 64.5M）已于 18:02:50 启动。

## 训练期 DEV-500（64 局，仅 Red / 白注，EMA）观察

起点后 16 次验证中，最高 **57.81%**（update 440 & 520），平均在 ~50% 上下波动。`best.pt` 取 update 440（step 28.84M），best DEV 胜率 0.578125。64 局验证的 95% 置信区间很宽（约 ±12 个百分点），不能过度解读单次数值；与矩阵中 FINAL-3000 白注 64.27% 的差异也来自种子集不同。

## 官方客户端直播（4× 游戏速度，音频开启，stage1 latest raw）

- 连续 3 局会话（patched start endpoint；新全解锁存档 profile 2）：
  1. 种子 `T671EEEE`：**Ante 6 / Round 17**，Chips 27,140，297 moves，466.8 s，败。
  2. 种子 `IE456DS9`：**Ante 8 / Round 24**，Chips 98,079，312 moves，628.2 s，败——**打到最终底注的最后一个 Round，仅差 1,921 分**（98,079 vs 目标 100,000 左右）。这是目前直播最深的一局。
  3. 第三局又出现种子 `IE456DS9`（`live_steam` 未指定种子时疑似复用了上一个种子），进行中。
- 4× 速度下两局均无 lockstep divergence、无报错；3 局自动衔接成功（说明启动补丁有效）。
- 当前直播仍用阶段 1 检查点；下一轮会切到阶段 2 `best.pt` EMA。

记录：`logs/live-newprofile-4x.log`。

## 追加：阶段 2 `best.pt` EMA 的首次直播通关（18:17）

- 切换到阶段 2 `best.pt` EMA 后，显式种子队列首局 `QB8AV6KR`（Red Deck / White Stake，4× 速度）：
  **`=== WIN! | seed=QB8AV6KR | Ante 9 Round 24 | Chips 133,540 | $4 | 385 moves in 708.3s ===`**
- 这是自训模型第一次在官方 Balatro 客户端 live 中通关（通过了 Ante 8 最终 Boss；133,540 分 > 100,000 目标）。
- 第一局结束后自动切到**不同的**下一个种子 `66EA6U43`（并继续排队 `ULELDIWS`、`XYM1DI7X`），不再重复同一种子。
- 日志：`logs/live-stage2-QB8AV6KR.log`、`logs/live-stage2-66EA6U43.log`；种子队列 `runs/live-seed-queue.txt`。

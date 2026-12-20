# 阶段 4 结果与 2026-12-19 晚间收尾

- 阶段 4 完成：2026-12-19 22:53:35（+08:00）
- 起止：19:24:52 → 22:53:35，约 **3 小时 28 分 43 秒**
- 训练起点：阶段 3 `latest.pt`（step 64,552,960 / update 985）
- 训练终点：`runs/stage4/latest.pt`，**step 150,011,904 / update 2289**
- `best.pt`：**step 149,422,080 / update 2280**，训练期 DEV 最高 5.625%（n=960）
- 设置（README Stage 4）：`--backs all --stakes 6,7,8,8 --total-steps 150000000 --lr-muon 2.5e-4 --lr-adam 1.25e-4 --ent-tac 0.0015 --ent-mac 0.0015 --eval-all-decks --eval-stake 8 --lr-plateau-patience 10 --lr-min-scale 0.25`；仍省略 `--compile`（无 Windows Triton）
- 日志：[stage4-train.log](./logs/stage4-train.log)｜命令：[stage4-command.txt](./logs/stage4-command.txt)｜[config.json](./PRNT/runs/stage4/config.json)

## 阶段 4 正式矩阵评测（FINAL-3000，15 牌组 × 白 100 / 金 200 局）

| 模型 | 白注（n=1500） | 金注（n=3000） | 平均最高底注 白/金 |
|---|---:|---:|---:|
| 阶段 1 latest raw | 59.40% | 0.27% | 7.79 / 3.62 |
| 阶段 2 latest raw | 61.67% | 0.80% | 7.90 / 4.11 |
| 阶段 3 latest raw | 71.20% | 2.03% | 8.21 / 4.62 |
| **阶段 4 latest raw** | **78.53% (1178/1500)** | **7.63% (229/3000)** | **8.24 / 4.99** |
| **阶段 4 best EMA** | **79.67% (1195/1500)** | **7.97% (239/3000)** | **8.32 / 5.05** |

- 整体最佳是 **阶段 4 `best.pt` EMA**（白注 79.67%、金注 7.97%）；`latest.pt` raw（评测标准口径）也达到白 78.53% / 金 7.63%。
- 相对阶段 3 `latest` raw：白注 **+7.33 pp**，金注 **+5.60 pp（约 3.8 倍）**，平均最高底注 +0.03 / +0.37。
- 距 PRNT 作者全六阶段（311M 步、白 92.9% / 金 17.7%）仍有差距：白 -13.2 pp、金 -9.7 pp；当前在 150M / 311M。
- 输出：`runs/stage4-eval-matrix-final-latest-model.json`、`runs/stage4-eval-matrix-final-best-ema.json`；日志 `logs/stage4-eval-matrix-final-latest-model.log`、`logs/stage4-eval-matrix-final-best-ema.log`。

### 白注分牌组（stage4 latest raw，100 seeds/deck）

Blue 88%、Ghost 85%、Zodiac 85%、Magic 84%、Yellow 84%、Red 83%、Erratic 82%、Nebula 82%、Anaglyph 80%、Green 80%、Abandoned 79%、Checkered 77%、Plasma 64%、Black 64%、Painted 61%。

- best EMA 的白注最高：Zodiac 93%、Checkered 86%、Ghost 85%、Blue 85%、Red 83%。

### 金注分牌组（stage4 latest raw，200 seeds/deck）

| 排名 | 牌组 | 胜率 | 平均最高底注 |
|---:|---|---:|---:|
| 1 | **Blue** | **17.0%** (34/200) | 5.72 |
| 2 | Yellow | 12.5% (25/200) | 5.61 |
| 3 | Ghost | 12.5% (25/200) | 5.32 |
| 4 | Zodiac | 11.0% (22/200) | 4.98 |
| 5 | Green | 10.5% (21/200) | 5.41 |
| 6 | Magic / Nebula | 8.5% 各 | 5.10 / 4.62 |
| 8 | Checkered | 8.0% (16/200) | 5.44 |
| 9 | Erratic | 6.0% (12/200) | 4.87 |
| 10 | Red / Abandoned | 5.0% 各 | 4.93 / 4.75 |
| 12 | Anaglyph | 4.0% (8/200) | 4.56 |
| 13 | Painted | 3.5% (7/200) | 5.04 |
| 14 | Black | 1.5% (3/200) | 3.43 |
| 15 | Plasma | 1.0% (2/200) | 5.02 |

- best EMA 金注最高：Blue 20.5%、Yellow 16.5%、Green 11.5%、Magic 9.0%、Ghost 8.5%、Zodiac 8.0%。
- 如恢复直播，按金注胜率从高到低的推荐新序：**Blue → Yellow → Ghost → Zodiac → Green → Magic → Nebula → Checkered → Erratic → Red → Abandoned → Anaglyph → Painted → Black → Plasma**（同胜率按平均最高底注排序；阶段 4 最新版）。

## 今晚直播收尾（已结束）

- 按用户要求，阶段 4 完成（22:53:35）后**结束直播**：停止牌组轮换脚本、停止 Balatro/BalatroBot、关闭 OBS、关闭 overlay/dashboard 本地服务；直播姬也已不在运行进程列表（用户/系统已关闭），所有相关端口 12346/4455/8770/8771 已关闭。
- 最终直播战绩（仅直播角标统计，**不计入训练/评测**）：**1 胜 / 46 负 / 1 中断**。唯一胜局是轮换到 Ghost Deck 的 `F3IGY9RK`：`=== WIN! | Ante 9 Round 30 | Chips 604,644 | 354 moves in 833.3s ===`（阶段 3 latest raw、金注、4×、官方客户端）。
- 轮换覆盖：Blue（旧记录）、Yellow、Green、Ghost、Zodiac、Nebula、Red、Abandoned、Anaglyph、Checkered（结束前正在打）；记录见 `stream/live_record.json`。直播最后画面截图：`stream/obs-live-end-20261219.png`。
- 说明：期间（20:04）有一局 `TSIF8DPG` 在 cash_out 时遇到 BalatroBot 连接被拒，按“中断”记录，随后自动换新种子继续；20:20 后没有再出现 lockstep divergence。

## 明天继续（已暂停，未启动阶段 5）

- 用户要求“训完这一轮明天再训练”；阶段 4 已完成，**没有启动阶段 5**。
- 下次从 `PRNT/runs/stage4/latest.pt` 续阶段 5：`--backs all --stakes 6,7,8,8 --total-steps 250000000 --lr-muon 2.5e-4 --lr-adam 1.25e-4 --ent-tac 0.0015 --ent-mac 0.0015 --eval-all-decks --eval-stake 8 --lr-plateau-patience 10 --lr-min-scale 0.25`（其余同 stage4；不使用 `uv run`，直接用 `.venv\Scripts\python.exe`）。命令记录：`logs/stage5-command.txt`（仅保存，未执行）
- 直播如重开：建议从阶段 4 的检查点里选（`best.pt` EMA 整体胜率最高：白 79.67% / 金 7.97%），并按新的金注排序轮换；直播记录文件 `stream/live_record.json` 仍是 1 胜 / 46 负 / 1 中断，重开前由用户决定是否清零。

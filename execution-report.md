# 执行报告：PRNT Red Deck / White Stake 20M 步里程碑与直播链路验证

- 执行日期：2026-12-19（UTC+8）
- 任务范围：按用户确认的路线，只做 PRNT 自训；**完全不使用 AnteZero**（没有下载、部署或评测它）
- 相关文档：[调研报告](./daybreak-cr-research-report.md) ｜ [训练与直播路线方案](./balatro-training-livestream-roadmap.md)
- **18:00 阶段 2**：全 15 副牌 × 8 赌注，34.5M 步完成并评测，详见 [stage2-results.md](./stage2-results.md)。
- **19:21 阶段 3**：高赌注 6/7/8，目标 64.5M 完成并评测；白注 **71.20%**、金注 **2.03%**（阶段 2 为 61.67% / 0.80%）；**Blue Deck 成为最高胜率牌组**（白注 83%、金注 7.0%），直播已切到 Blue Deck + 金注；详见 [stage3-results.md](./stage3-results.md)。
- **19:25 阶段 4 启动**：从 `stage3/latest.pt`（64.55M）接续，目标 150M，`--eval-all-decks --eval-stake 8`，学习率 2.5e-4 / 1.25e-4；直播角标已切到阶段 4 指标（4× 速度、音频开启、每局更新直播战绩）。
- **22:53 阶段 4 完成并收尾**：到 **150,011,904 步**；正式矩阵最新 raw 白注 **78.53%** / 金注 **7.63%**，`best.pt` EMA 白注 **79.67%** / 金注 **7.97%**；详见 [stage4-results.md](./stage4-results.md)。按用户要求，阶段 4 完成后**结束直播并暂停训练**（未启动阶段 5；下次从 `stage4/latest.pt` 续 target 250M，命令已存 `logs/stage5-command.txt`）。直播最终战绩（仅角标）：1 胜 / 46 负 / 1 中断；金注首次通关为 Ghost Deck 种子 `F3IGY9RK`（Ante 9 / 604,644 分）。
- **外部项目调研**：`WalterSumbon/balatro-ai` 的“80% 胜率”核查见 [balatro-ai-review.md](./balatro-ai-review.md)。
- **12-20 上午（Blue 金注专训）**：从阶段 4 best 续训 `b_blue + stake 8` 至 175,046,656 步；同一批 FINAL 前 500 个 Blue/Gold 种子上 16.80% vs 阶段 4 best 16.40%（p≈0.90，无显著提升），直播继续用阶段 4 best EMA；Blue 金注直播已重开、OBS/角标/战绩统计已恢复，详见 [bluegold-day2-results.md](./bluegold-day2-results.md)。
- **12-20 上午（Qwen L1 原型）**：Qwen2.5-1.5B-Instruct 对 PRNT 宏观 top-K 动作做重排；100 个固定 FINAL 种子上基线 15/100，v1 13/100，加强“默认 A”提示后的 v2 15/100（覆写率 15.9%，仍有位置偏置、几乎只选 B）→ **未超过 PRNT，暂不接入直播**；详见 [qwen-l1-pilot.md](./qwen-l1-pilot.md)。

## 一、结果摘要

- **阶段 1 训练完成**：PRNT @ `e10c2ecf71af`，Red Deck / White Stake，`20,054,016` 环境步、306 次更新，`2026-12-19 15:59:35 → 16:37:50`，约 **38 分 15 秒**，退出码 0。
- **主要评测（按 PRNT README 的评测口径）**：`latest.pt` 的原始 model 权重，在 `FINAL-3000` 的 Red Deck / White Stake 上 **1650 / 3000 = 55.00%**（95% Wilson CI 53.21%–56.77%），平均最高底注 7.74，最高到达底注 9。评测耗时 77.7 秒。结果文件：[stage1-eval-final-latest-model.json](./runs/stage1-eval-final-latest-model.json)。
- **次要评测**：训练中按 DEV 选出的 `best.pt`（update 200 / 13,107,200 步）用 EMA 权重在 `FINAL-3000` Red Deck / White Stake 上 **1445 / 3000 = 48.17%**（95% CI 46.38%–49.96%），平均最高底注 7.52。结果文件：[stage1-eval-final-best-ema.json](./runs/stage1-eval-final-best-ema.json)。
- **弱对照**：均匀随机合法动作策略同样本 `0 / 3000` 胜，平均最高底注 1.00（[stage1-eval-final-random.json](./runs/stage1-eval-final-random.json)）。只作为最弱基线。
- **官方游戏实测成功**：用自训 checkpoint（`demo-ckpt-10.49M.pt`，即 update 160 的 `best.pt` EMA）通过 `prnt.live_steam` + BalatroBot 在官方 Balatro 客户端完成一整局：种子 `DEMO26A3`，187 步、7 分 42 秒，结束于 **Ante 7 / Round 21**（未通关），全程无 lockstep divergence。结束画面：[obs-demo-seed3-final.png](./stream/obs-demo-seed3-final.png)。
- **最终 20M 检查点也在官方客户端跑了一整局**：`latest.pt` raw model（`--no-ema`），种子 `8HLL3P7F`，222 步、约 348 秒，Ante 5 / Round 15 结束（Chips 16,080 / 22,000），退出码 0、无 divergence；CPU 与 CUDA 推理结果一致。**但该种子在 FINAL-3000 批量评测中为胜局（同一模拟器单独回放也是 Ante 9 / 24 rounds / 263 steps），live 实际却输了**——说明 `live_steam` 的决策路径（动作/合法性过滤、观测或其它细微差异）与 `evaluate_model` 并非完全等价。这是正式直播前必须继续校准的问题，离线 55% 评测结果本身来自未改动的 PRNT 评测函数。
- **直播链路**：OBS 只用作本地合成器（不推流）；新建 OBS 配置/场景 `BalatroAI`，把官方游戏画面与 AI 标识/训练指标角标合成为投影窗口 `投影 - 输出`。用户已把这个窗口加入 B 站**直播姬**的窗口捕捉来源（`窗口捕捉 3`），并在直播姬内自行开播。**未使用 OBS 向 B 站推流。**
- **音效已修复**：BalatroBot 默认启动会把 Balatro 音量置 0 并静音；加 `--audio` 重启后设置变为 `volume=50 / music_volume=100 / game_sounds_volume=100`，直播姬的 Desktop Audio 未静音，用户确认“有声音了”。

## 二、环境构建（全部放在 `E:\model` 或系统标准位置）

| 组件 | 版本 / 位置 | 备注 |
|---|---|---|
| GPU / 驱动 | RTX 5080 16 GB，驱动 610.88，compute capability 12.0 | 已实测 CUDA matmul（bf16）成功 |
| CPU / 内存 | Ryzen 9 9950X3D，32 线程 / 61.6 GB | — |
| Python 3.12 | `E:\model\.tools\python\cpython-3.12-windows-x86_64-none\python.exe`（3.12.13） | 由 uv 管理，未动系统 Python 3.13 |
| Rust | stable 1.100.1（默认）；jackdaw 的 `rust-toolchain.toml` 要求 1.98.1，也已安装 | `RUSTUP_HOME=E:\model\.tools\rustup`，`CARGO_HOME=E:\model\.tools\cargo`，下载走 rsproxy 镜像 |
| MSVC Build Tools | Visual Studio Build Tools 2022 17.14.47（C++ workload） | 由 winget 安装；`cl.exe` 14.44.35207 |
| PyTorch | **2.14.1+cu130**，装在 `E:\model\PRNT\.venv` | 由官方 cu130 Windows 轮子安装（`torch.cuda.is_available()==True`，`torch.version.cuda==13.0`） |
| PRNT | `E:\model\PRNT`，commit `e10c2ecf71afa73ca3dd684003cd813249d881de` | MIT；虚拟环境 `.venv` |
| jackdaw | `0.3.2`（PRNT 锁定 tag） | MIT；已归档但已固定 |
| BalatroBot | CLI 1.5.2；mod 源码 tag v1.5.2（manifest 显示 1.5.1） | `E:\model\.tools\bin\balatrobot.exe` |
| 官方游戏 | `D:\Program Files (x86)\Steam\steamapps\common\Balatro`，**1.0.1o-FULL** | 已实读 exe 版本串确认 |
| Lovely | v0.10.0，`winmm.dll` → 游戏目录 | 4,895,232 字节；未用旧 `version.dll` |
| Steamodded | 26.1002.0 → `%APPDATA%\Balatro\Mods\smods` | 官方 Windows 安装文档步骤 |
| OBS | 32.1.2；新 profile / scene collection：`BalatroAI` | 原有 `未命名` 配置保留未改 |

**注意：`uv sync` 依据仓库 `uv.lock` 会把 PyTorch 换回 CPU 版 2.15.0。** 后续运行必须用 `E:\model\PRNT\.venv\Scripts\python.exe`（不要直接 `uv run`，除非 `--no-sync`）。GPU 轮子缓存在 `E:\model\.cache\wheels\torch-2.14.1+cu130-cp312-cp312-win_amd64.whl`（SHA-256 `0a09031e93632d14ef49553acd6211ece3ae9cdc0969a369b8c24e3cc4d15be9`）。环境变量可 dot-source `E:\model\.tools\env.ps1`。

### 2.1 验证记录

- `prnt` import、`prnt._fast`、`jackdaw` import 正常。
- `pytest -q`：**54 passed**（CPU torch 环境一次；换 CUDA torch 后再次 54 passed）。
- 小训练 smoke：`runs/smoke1`，512 步，exit 0，loss/step 正常，`latest.pt` 写出。
- 全配置单步 benchmark：`runs/bench1`，65,536 步，10.7 秒，首步约 8,577 steps/s。
- BalatroBot `health` 返回 `{"status":"ok"}`；官方游戏由 mod 加载（Lovely 0.10.0 + Steamodded v26.1002.0 + BalatroBot 1.5.1）。
- 自训前的 bench1 checkpoint 用 `live_steam` 在官方客户端跑过 18 步至 Ante 1 Round 3（种子 SMOKE123），证明链路可通。

## 三、阶段 1 训练

命令记录：[stage1-command.txt](./logs/stage1-command.txt)。要点：

```
python -u -m prnt.train --run-dir E:\model\PRNT\runs\stage1 \
  --backs b_red --stakes 1 --total-steps 20000000 \
  --num-envs 512 --num-threads 16 --rollout-steps 128 --ppo-epochs 1 \
  --minibatch-size 4096 --microbatch-size 1024 --d-model 256 --n-layers 4 \
  --lr-muon 1e-3 --lr-adam 5e-4 --ent-tac 0.003 --ent-mac 0.005
```

- **唯一偏离 README 命令的地方：省略了 `--compile`。** 本机 CUDA 版 PyTorch 没有可用的 Windows Triton（`triton spec None`；`torch.compile(..., backend='inductor')` 抛 `TritonMissing`）。Eager 模式实测约 8.5–9.1k steps/s，已经够快，因此不冒环境风险。
- 日志：[stage1-train.log](./logs/stage1-train.log)；指标：[runs/stage1/metrics.jsonl](./PRNT/runs/stage1/metrics.jsonl)；模型（未随仓库发布，权重约 58.7 / 58.6 MB）：`PRNT/runs/stage1/latest.pt`、`PRNT/runs/stage1/best.pt`。
- 模型规模：训练日志显示 **4,430,600 参数**；512 并行环境、16 线程、`T=128`，每更新 65,536 步。
- 末次记录：[update 306, step 20,054,016]，训练期滚动胜率（训练分布、非 held-out）约 44.9%，平均 ante 7.31；`latest.pt` 的 `global_step=20,054,016`。
- 训练期间 DEV-500 上每 20 次更新做 64 局 EMA 验证（仅用于选 checkpoint，方差大）：0.00% (upd 20) → 4.69% (upd60) → 15.62% (upd100) → 32.81% (upd160) → **48.44% (upd200)** → 42.19% (upd300)。`best.pt` 停在 upd 200。
- 观测到训练运行时显存约 5–7 GB（含 OBS 预览时的一次采样约 6.8 GB），GPU 温度约 50–55 °C。

## 四、最终评测

评测脚本：[eval_red_white.py](./tools/eval_red_white.py)；协议为 `FINAL-3000` 种子集（与训练/调参种子分离，`split_sha256=35e784…`）、greedy、batch 256、16 线程。

| 评测 | 权重 | 胜局 / 局数 | 胜率（95% CI） | 平均最高底注 | 输出 |
|---|---|---:|---:|---:|---|
| 主要（对应 README `latest.pt --no-ema`） | `latest.pt` raw `model` | 1650 / 3000 | **55.00% (53.21–56.77)** | 7.74 | [JSON](./runs/stage1-eval-final-latest-model.json) |
| 次要 | `best.pt` `ema` | 1445 / 3000 | 48.17% (46.38–49.96) | 7.52 | [JSON](./runs/stage1-eval-final-best-ema.json) |
| 弱对照 | 均匀随机合法动作 | 0 / 3000 | 0.00% (0.00–0.13) | 1.00 | [JSON](./runs/stage1-eval-final-random.json) |

**怎么读这些数字：**

- 这只是路线里的**阶段 1（20M 步、单牌组 Red/White）**，不是 PRNT 论文式全量结果。PRNT 作者报告的是 311M 步、六阶段、15 副牌平均值（White≈92.9%、Gold≈17.7%）；我们的 55% 与之**不可直接比较**，不能算“复现失败”也不能算“已复现”。
- `latest.pt` 与 `best.pt` 的权重/选择方式不同：前者是最终步的 raw model，后者是 DEV-64 上选出的 EMA；二者在 FINAL-3000 上差约 6.8 个百分点。不要把 best 与 latest 的差异当作模型变强/变弱的因果；64 局 DEV 选择本身噪声很大。
- 下一步若用户批准，按路线继续阶段 2–6；当前没有开始。

## 五、官方游戏 + 自训检查点 + 直播链路

### 5.1 成功的一整局（自训 10.49M 检查点）

- 检查点副本：`E:\model\runs\demo-ckpt-10.49M.pt`（来自 `runs/stage1/best.pt` @ update 160，EMA）。
- 调用：`python -m prnt.live_steam --checkpoint ... --deck b_red --stake 1 --seed DEMO26A3 --delay 0.4 --cash-out-wait 1.5 --games 1 --device cpu`。
- 结果：**187 步，462.2 秒，GAME OVER，Ante 7 / Round 21，Chips 18,073 / 35,000，未通关；退出码 0，无 divergence。** 日志：[live-demo-10485760-seed3.log](./logs/live-demo-10485760-seed3.log)。OBS 投影画面截图：[obs-demo-seed3-final.png](./stream/obs-demo-seed3-final.png)。
- 对应模型在 FINAL-3000 的评测胜率约 48%，这一局到达 Ante 7 但未赢是符合其水平的表现；它验证了“真实自训检查点能通过官方客户端持续打完整局”。

### 5.2 遇到的真实问题与处理（重要）

1. **未解锁卡池导致 lockstep divergence。** 先用 `DEMO26A1` 与 `DEMO26A2` 两个种子时，`live_steam` 分别在 step 29、step 59 的 `after cash_out` 报 `DivergenceError`（模拟器商店出的 `j_onyx_agate` / `j_wee` 在真实游戏里不存在，被换成了 `j_rocket` / `j_obelisk`）。核对存档：该账号 `meta.jkr` 的 `unlocked` 缺少 11 个条件解锁小丑（`j_astronomer, j_caino, j_glass, j_hit_the_road, j_merry_andy, j_onyx_agate, j_satellite, j_seeing_double, j_triboulet, j_wee, j_yorick`）和 `v_illusion`，而 jackdaw v0.3.2 的 live lockstep 按全解锁卡池生成。**这是官方实时演示层的兼容问题，不影响离线训练/评测。**
2. **为完成直播验证，临时使用“解锁演示 meta”。** 已完整备份原存档；用 `tools/make_unlocked_meta.py` 在原始 `meta.jkr` 解码后的 Lua 表里补上这 12 个解锁标记并重压成 raw-deflate，得到 `runs/meta-unlocked-demo.jkr`。它只用于官方客户端演示和 lockstep 对齐，**未改模型、训练数据或评测结果**。**演示结束后已停止游戏并恢复原存档/原 meta；五个关键文件与初始备份 SHA-256 全部一致**（`backups\20261219-152651\Balatro-AppData`、`runs\meta-before-demo.jkr` 仍为备份）。
3. **BalatroBot 默认静音（已修复，用户确认）。** `--audio` 默认关；其 `settings.lua` 在启动时把 `G.SETTINGS.SOUND.*=0`、`G.F_MUTE=true`。在用户报告“直播没有音效”后，重新以 `--audio` 启动（`BALATROBOT_AUDIO=1`），实测 `settings.jkr` 已为 `volume=50, music_volume=100, game_sounds_volume=100`；直播姬中 `Desktop Audio` 未被静音（volume≈0.97，设备为扬声器 HECATE G1500 BAR），用户确认“有声音了”。重启会从当前开始的种子重新打一局（这是启用音效的必要代价）。**演示结束后恢复原存档时 `settings.jkr` 也已恢复为原始备份（因此将来再开直播需要再次以 `--audio` 启动 BalatroBot）。**
4. **OBS 只做画面合成，不推流。** 因为有“只能用直播姬”的限制，实际直播链路是：官方 Balatro → OBS `window_capture` + 透明 `browser_source` 角标 → OBS 程序投影窗口 `投影 - 输出` → **B站直播姬**的 `窗口捕捉 3` → 直播姬开播。用户已在直播姬中添加了该窗口源；平台推流/私密设置由用户操作，我没有替用户点开播。直播姬的 `Desktop Audio` 负责采集游戏声音；OBS 投影窗口自身不带音轨。

### 5.3 直播画面

- OBS profile/scene collection：`BalatroAI`（原 `未命名` 保留）。
- 场景：`Balatro AI 直播`；来源：`Balatro 官方画面`（window_capture 绑定 `Balatro:SDL_app:Balatro.exe`）、`AI 直播角标`（browser_source → `http://127.0.0.1:8771/overlay.html`）。
- 输出：1920×1080、30 fps、x264、6000 kbps（仅 OBS 本地录制测试用；直播姬自己负责编码/推流）。一次 6 秒本地录制测试：0 掉帧，约 4.4 MB MP4（录屏未随仓库发布）。
- 透明角标（`stream/overlay.html` + `stream/overlay_server.py`，:8771）显示：左上 `AI 自动操作 · 非真人 · 私密测试`；下方 `训练在模拟器进行 · 画面为官方 Balatro 客户端上训练中检查点的实时对局`；右上自训阶段、PPO 步数、训练速度、最新验证与“训练中的自训检查点 · 非最终成果”。不遮挡主要手牌区；截图见 [obs-preview-scene-gameplay.png](./stream/obs-preview-scene-gameplay.png) / [obs-demo-final-progress.png](./stream/obs-demo-final-progress.png)。
- 用户已在直播姬侧确认“有声音了”。**平台侧“仅自己可见/私密测试”选项是否实际开启、直播是否成功对外可访问，不在我的自动验证范围内**（用户负责直播姬操作）。

### 5.4 最终 20M 检查点的 live 验证（结果不一致）

- 为做“最好检查点的展示”，从批量评测里取了一个被 `latest.pt`（raw model）判为胜的种子 `8HLL3P7F`（FINAL-3000 索引 1，outcome=true）。直接在同一套 `FastBalatroVecEnv` 单环境回放确认：**win，Ante 9，24 rounds，263 steps**。
- 官方客户端 live 实际结果（开音效后；CPU 与 CUDA 推理各跑一次，结果一致）：**GAME OVER，seed `8HLL3P7F`，Ante 5 / Round 15，Chips 16,080，222 moves，约 348 秒**。日志：[live-demo-final-8HLL3P7F-audio.log](./logs/live-demo-final-8HLL3P7F-audio.log)（CPU）、[live-demo-final-8HLL3P7F-cuda-audio.log](./logs/live-demo-final-8HLL3P7F-cuda-audio.log)（CUDA，同样败局）；最终帧：[obs-demo-final-cuda-final.png](./stream/obs-demo-final-cuda-final.png)。两次均退出码 0、日志中无 divergence/deviation。
- **结论：** 官方客户端链路能稳定跑完整局且无 lockstep 报错（临时全解锁 meta 生效），但 live 实际轨迹没有复现批量评测中该种子的胜局。可能来自 `live_steam` 的合法性/动作过滤、观测重编码或其它细微差异（不是单纯 CPU vs CUDA bf16，因为两者同结果；也未再深入排查）。因此：**“批量评测 55%”是当前离线评测路径的结果；“官方直播可复现的胜率/棋力”尚未验证，需要校准 live 路径或重新用 live 方式评测。**

## 六、备份与回滚（已完成）

- 初始完整备份：`E:\model\backups\20261219-152651\`，含 `Balatro-AppData`（meta/profile/save）、Steam userdata、原 OBS 配置、未装 mod 的完整游戏目录、`appmanifest_2379780.acf` 与 SHA-256 清单。
- 刚启动后做过的 smoke 后状态另存 `Balatro-AppData-post-smoke`；seed3 演示后状态另存 `Balatro-AppData-post-seed3`。
- OBS 新建 profile/collection 而不覆盖 `未命名`；`%APPDATA%\obs-studio` 原配置也在备份里。
- 展示结束后已关闭 Balatro/BalatroBot/OBS，按备份恢复用户的原 `1`、`settings.jkr`、`steam_autocloud.vdf`；`1\meta.jkr`、`1\profile.jkr`、`1\save.jkr`、`settings.jkr`、`steam_autocloud.vdf` 五个文件与初始备份 SHA-256 全部一致。**原存档已恢复；临时解锁 meta 只存在于 `runs/meta-unlocked-demo.jkr` 和演示日志中，不再写入游戏目录。**
- **保留但仍安装的修改**：Lovely `winmm.dll`、Steamodded、BalatroBot mod 仍在游戏/Mods 目录；OBS 新 profile/scene 仍在（原 `未命名` 保留）；后台的 dashboard/overlay 服务已关闭；直播姬进程未被关闭（那是用户启动的）。如需连 mod 一并清理，可另行按安装文档移除。

## 七、未完成 / 下一步

- 目前只完成用户批准的**阶段 1（20M 步）**；路线中的阶段 2–6 全量训练（最高 311M 步、15 副牌 × 8 赌注）尚未开始，需要用户看过报告后再决定。
- 完整 311M 步的 15 副牌白/金注评测未跑。
- **live 与离线评测的差异要先解决**（见 5.4）：目前不能拿离线 55% 当作直播中可复现的胜率。可能的下一步是比较 `live_steam` 的 `filter_balatrobot_mask` / action decoding 与 `FastBalatroVecEnv` 的 action mask；或直接用 live 方式跑固定种子集合取得独立胜率。临时解锁档案只是解决 lockstep 报错，没有解释这一步。
- 正式“训练实况”固定档期、公开首播、真实训练中的直播间编排（用户已选择先私密测试后定档期）尚未安排。
- **如果要长期稳定地用官方客户端做 lockstep 直播**，需要方案解决卡池/解锁差异：例如为直播单独准备全解锁档案（不动主存档）、或训练/评估也按账号实际解锁池过滤、或选择未触发锁定物品的种子。当前 jackdaw 0.3.2 的 live 路径并不会按 profile 自动适配。
- 若继续训练，建议先把 GPU 版 torch 的安装方式固化（不要直接 `uv sync`），并考虑有无 Triton Windows 轮子再决定是否启用 `--compile`；当前 eager 已可用。

## 八、关键文件索引

- 训练日志：`logs/stage1-train.log`；命令：`logs/stage1-command.txt`；指标：`PRNT/runs/stage1/metrics.jsonl`；模型：`PRNT/runs/stage1/latest.pt`、`best.pt`
- 评测：`runs/stage1-eval-final-latest-model.json`、`runs/stage1-eval-final-best-ema.json`、`runs/stage1-eval-final-random.json`；脚本 `tools/eval_red_white.py`
- 自训直播：`logs/live-demo-10485760-seed3.log`；截图 `stream/obs-demo-seed3-final.png`；最终检查点展示日志 `logs/live-demo-final-8HLL3P7F-audio.log`
- 媒体/角标：`stream/overlay.html`、`stream/overlay_server.py`、`stream/obs-preview-scene.png`、`stream/obs-preview-scene-gameplay.png`
- 临时解锁：`tools/make_unlocked_meta.py`、`runs/meta-before-demo.jkr`、`runs/meta-unlocked-demo.jkr`
- 备份：`backups/20261219-152651/`

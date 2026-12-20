# daybreak-cr 调研报告：仓库核对、Balatro 生态与本机路线建议

- 调研日期：2026-12-19（UTC+8）
- 调研方式：公开信息案头调研（GitHub 页面／API／raw 文档、arXiv、官方规则页与公开资料）。**没有克隆仓库、没有安装任何工具、没有运行项目代码、没有训练、没有开播。**
- 快照：`Jason-XII/daybreak-cr` main `693057d`（2026-11-12）；`njiedev/PRNT` main `e10c2ec`（2026-12-16）；`namecallfilter/antezero` master `4475dad`（2026-12-03）；`TylerFlar/jackdaw-balatro` `8a26e59`（2026-12-05）。
- 配套方案：[小丑牌本地模型：训练与 B 站直播路线方案](./balatro-training-livestream-roadmap.md)
- 阶段 1 执行结果：[execution-report.md](./execution-report.md)
- **后续决策（2026-12-19，用户在选项确认后）：** 只做 PRNT 自训，**完全不使用 AnteZero**（不下载、不部署、不评测，不用作基线或预热）。本报告仍保留对 AnteZero 的调研记录，但执行选择以[路线方案的决策记录](./balatro-training-livestream-roadmap.md#10-决策记录2026-12-19)为准。

## 一、核心结论

1. **你给的仓库不是小丑牌（Balatro）项目。** `Jason-XII/daybreak-cr` 的标题是“Daybreak CR：国际服名人堂级别的皇室战争 AI”，README 第一行是 “Clash Royale imitation learning”。它是《皇室战争》（Clash Royale）的模仿学习 + 强化学习项目，和 Balatro 没有关系。
2. **它不能直接拿来训练小丑牌模型。** 它依赖私有的 `clapha-engine`、私有客户端内存读取器、未公开的回放数据和模型权重；仓库没有 Release、没有权重文件，也没有 LICENSE。作者在 issue 中明确表示引擎、读取器、权重和回放数据都不能分享。
3. **小丑牌已经有可落地的开源 RL 栈（截至 2026-12）。** 最相关的是：`jackdaw-balatro`（MIT，Rust 位精确模拟器）＋ `PRNT`（MIT，纯 PPO 训练配方，作者称在 RTX 4060 笔记本上约 20 小时训出 4.4M 参数模型）＋ `BalatroBot`（MIT，官方游戏内的 JSON-RPC 接口）。`AnteZero`（MIT，已有发布权重）和它的官方游戏内 mod 是现成的基线／演示选项。
4. **推荐路线（供你随后决定，本次未执行）**：在快速模拟器里做纯 RL 训练，把最佳检查点通过 BalatroBot 接到**官方 Balatro 客户端**上做实时演示与直播画面。这是目前同时满足“高水平潜力”“本机可训”“直播看到官方游戏画面”的最现实组合。
5. **本机硬件足够进入试验**：RTX 5080 16 GB（NVIDIA 驱动 610.88，计算能力 12.0）、Ryzen 9 9950X3D（16 核 32 线程）、61.6 GB 内存、Windows 11。PRNT 要求 NVIDIA GPU ≥ 8 GB 显存。但本机目前缺少 Rust 工具链和 MSVC 生成工具，且 RTX 50 系需要 CUDA 12.8+ 的 PyTorch 轮子；这些属于执行阶段的准备项，本次未安装。
6. **直播要如实标注**：推荐方案里 PPO 训练发生在模拟器，官方游戏画面是“训练中检查点／最佳检查点在真实客户端的实时对局演示”。直播画面不能暗示模型是在官方客户端里直接训练。B 站规则要求直播 AI 生成内容时在直播间显著标识，详见路线方案。

---

## 二、daybreak-cr 到底是什么

### 2.1 仓库事实（2026-12-19 查询）

| 项目 | 内容 |
|---|---|
| 仓库 | [Jason-XII/daybreak-cr](https://github.com/Jason-XII/daybreak-cr) |
| 定位 | “Daybreak CR：国际服名人堂级别的皇室战争 AI”；README 标题为 “Clash Royale imitation learning” |
| Stars / Forks / Open issues | 121 / 28 / 2（GitHub API 当时数值） |
| 创建 / 最近 push | 2026-09-12 / 2026-11-12（UTC） |
| 默认分支 / HEAD | `main` / `693057d14dd6f82f193050659a2bf20479f6f5e2` |
| 语言 | Python 约 663 KB；C 约 5.6 KB |
| Releases / 权重 | 无 GitHub Release；仓库树中未见 `.pt` 等权重文件 |
| LICENSE | **没有 LICENSE 文件**；GitHub API `license=null` |
| 文档 | [README](https://github.com/Jason-XII/daybreak-cr/blob/main/README.md)、[docs/TRAINING.md](https://github.com/Jason-XII/daybreak-cr/blob/main/docs/TRAINING.md)、[docs/GAME_INTEGRATION.md](https://github.com/Jason-XII/daybreak-cr/blob/main/docs/GAME_INTEGRATION.md)、[docs/CONVERSION.md](https://github.com/Jason-XII/daybreak-cr/blob/main/docs/CONVERSION.md)、[docs/LIVE_PENDING_BUDGET.md](https://github.com/Jason-XII/daybreak-cr/blob/main/docs/LIVE_PENDING_BUDGET.md) |

### 2.2 它做了什么

README 里的管线一句话概括是：

> Replays → native engine → compact games → imitation learning → live play on Null's Royale or another client.
> （人类回放 → 原生引擎复现 → 紧凑对局数据 → 模仿学习 → 在 Null's Royale 等客户端上进行实时对战。）

顶层程序：

| 程序 | 作用 | README 注明的运行环境 |
|---|---|---|
| `convert.py` | 用原生引擎重放采集到的战斗，写出带双方输入与标签的归档 | Linux、Slurm |
| `train.py` | 模仿学习训练循环 | GPU、Slurm |
| `play.py` / `live.py` | 启动模拟器、读游戏内存、模型推理并点按屏幕 | Mac |
| `arena.py` | 两个模型在原生模拟器里的成对对战 | Linux、Slurm |
| `ppo.py` | 从 IL 模型继续做 PPO（独立的 critic、learner/actor 分离） | GPU、Slurm |
| `loop.py` | 围绕 PPO 的改进循环：冻结冠军、门控评估、晋级、回滚、任务恢复 | Slurm 登录节点 |

网络结构包括 `cr/observation.py`、`cr/policy.py`、`cr/imitation.py`、`cr/engine.py`、`cr/matchmaking.py`、`cr/actors.py` 等，完全是皇室战争的观测、动作、词汇表、牌组池与引擎逻辑。**全仓库没有 Balatro 相关代码或数据**（仓库树里也搜不到 balatro/joker 路径）。

### 2.3 为什么不能直接复用到小丑牌

这不是“改一个游戏名”就行，缺的是整条关键链路：

- **引擎和模拟器不可得。** README 写明转换需要 `clapha-engine` native adapter；在线读取依赖客户端内存读取器，而 “The live clients' memory readers are private and never in this repository: each client is a folder outside it, `~/cr-clients/<name>`”。
- **作者明确不发布模型权重、读取器、数据和引擎。** [Issue #20](https://github.com/Jason-XII/daybreak-cr/issues/20) 中作者回复：  
  “Clapha-engine and the readers need to stay private. I cannot provide a model checkpoint.”  
  [Issue #22](https://github.com/Jason-XII/daybreak-cr/issues/22) 中作者回复：“模型权重和回访数据集等不能分享，请理解”。[Issue #21](https://github.com/Jason-XII/daybreak-cr/issues/21) 中也表示不会分享更新的回放数据。
- **没有开源许可证。** 仓库没有 LICENSE 文件，GitHub API 返回的许可证为 `null`。默认情况下不能把别人的代码、文档、资产直接复制、修改后再发布；可以学习它的思路，但不能把该仓库当成可直接复用的 MIT／Apache 素材。
- **训练规模也与本机不是同一量级。** `docs/TRAINING.md` 记录的主训练配置使用了多块 A100（PPO 的 learner 3～4 块 A100，actor 用多块 RTX 5090；IL 中型模型 3 块 A100 约 4.8 小时；原生数据转换要求 Linux + Slurm 等），还依赖游戏版本对应的原生引擎构建。硬搬到 Balatro 既没有意义，也没有可用部件。
- **可借鉴的只有一般方法论**：先模仿学习、再 PPO、做固定基准竞技场评估、冠军／挑战者门控与回滚、注意部署温度和模拟器—真实客户端差距。这些思想对后续 Balatro 工程有启发，但 Balatro 已有自己的开源实现，不需要从它搬代码。

**小结：`daybreak-cr` 从“小丑牌本地模型”的主路线里剔除；它最多作为一个皇室战争领域的架构案例。**

---

## 三、小丑牌（Balatro）开源生态（2026-12-19 快照）

### 3.1 关键项目总览

| 项目 | 作用 | 许可 | 状态／备注（API 或 README） |
|---|---|---|---|
| [coder/balatrobot](https://github.com/coder/balatrobot) | 官方游戏内 mod，提供 JSON-RPC 2.0 HTTP API | MIT | 最新 Release v1.5.2（2026-06-11）；86 stars；README 称可通过 API 完整控制选牌、商店、盲注、状态等 |
| [TylerFlar/jackdaw-balatro](https://github.com/TylerFlar/jackdaw-balatro) | Rust 写的位精确 Balatro v1.0.1o 模拟器，含 Python API、Gymnasium 风格环境、向量化环境与 BalatroBot 实时桥接 | MIT | 最新 Release v1.3.0（2026-12-05）；**2026-12-16 被 owner 归档为只读**；PRNT 依赖的是较早的 tag v0.3.2 |
| [njiedev/PRNT](https://github.com/njiedev/PRNT) | 纯强化学习 agent（Rust 环境 + PyTorch PPO），不做脚本启发式、不做排序求解器、不靠推理时搜索 | MIT | 2026-11-29 新建；main `e10c2ec`（2026-12-16）；3 stars；2 位贡献者；**无 Release、无权重文件**，需自己训练 |
| [namecallfilter/antezero](https://github.com/namecallfilter/antezero) | Rust 模拟器 + PPO agent + 可在官方游戏里看它对战的 Steamodded mod；已发布权重 | MIT | v0.2.0（2026-11-20），权重 `antezero-v0.2.0.pt` 35.7 MB；8 stars；已覆盖 15 副牌 × 8 个赌注 |
| [coder/balatrollm](https://github.com/coder/balatrollm) + [coder/balatrobench](https://github.com/coder/balatrobench) | 用 LLM 玩 Balatro 的 agent／公开排行榜 | MIT | LLM 路线；README 与榜单见后文 |
| [jarmstrong158/Balatron](https://github.com/jarmstrong158/Balatron) | 混合方案：PPO + 前向模拟的构筑规划器 + 战术启发式；**直接连官方游戏**训练 | MIT | 2026-03 创建，2026-08 后未更新；作者自述仍在研究中，WR 约 0.5% 量级，尚不能认为可靠通关 |
| [Jonathanace/Balatro-Gym](https://github.com/Jonathanace/Balatro-Gym) | Gymnasium 风格封装；演示用 BalatroBot 驱动真实客户端、HandyBalatro 512× 加速 | Apache-2.0 | README 的 Installation / Evaluation / Usage 仍写 “Coming soon”；最后一次 push 2025-12-01，属于早期原型 |
| [SleepyG11/HandyBalatro](https://github.com/SleepyG11/HandyBalatro) | 官方游戏的 QoL mod：可把速度调到最高 512×、跳过动画等 | GPL-3.0 | 用作高速评估／实验可选；GPL 有传染性，修改后再分发需注意 |

另外还有若干较早、资料不全的 Gym 封装（如 `ollezetterstrom/Balatro-gym`，3 stars，许可证为自定义的 NOASSERTION），未进入首选清单。

### 3.2 两个主候选：PRNT 与 AnteZero 对照

| 维度 | PRNT | AnteZero |
|---|---|---|
| 训练思路 | 纯 PPO；4 层 Entity Transformer，4.4M 参数；两种时间尺度的价值头（回合内战术 / 商店与盲注宏观）；训练中用了 Muon + AdamW | PPO；实体 Transformer；解耦 critic；跨 15 副牌和 8 个赌注的赌注课程学习 |
| 模拟器 | 包装 jackdaw（PRNT `pyproject.toml` 锁定 `jackdaw` tag `v0.3.2`），自建 `balatro-fast` 并行环境，512 个环境、约 4,200 步/秒 | 自研 Rust 模拟器（`antezero_sim`），与真实游戏 lockstep 校验 |
| 作者报告的成绩（关闭搜索） | 全部 15 副牌平均：白注 **92.9% ± 1.3%**（1,500 局）、金注 **17.7% ± 1.4%**（3,000 局），held-out seeds | 全部 15 副牌平均：白注 **约 94%**、金注 **约 12%**；全表约 1,024 局/格 × 120 格＝122,880 局，误差约 ±3% |
| 训练量（作者口径） | 311M PPO 步，约 20 小时，RTX 4060 笔记本 GPU；README 要求 NVIDIA GPU ≥ 8 GB；推理可在 CPU | PRNT README 称 AnteZero 此前用了约 8.7B steps；AnteZero README 未给出同等清晰的本机训练时长。**这两个数字为对方作者口径，未独立复现** |
| 权重可得性 | 未发现 GitHub Release 或权重文件；README 说明训练分 6 个阶段 | [v0.2.0 发布页](https://github.com/namecallfilter/antezero/releases/tag/v0.2.0) 有 35.7 MB 权重；必须用 v0.2.0 的代码加载 |
| 官方游戏实时演示 | 提供 `prnt.live_steam`（通过 BalatroBot JSON-RPC + jackdaw `LiveAdapter`）；README 给出 `uv run python -m prnt.live_steam --checkpoint ...` | 提供 Steamodded mod 和本地桥；在官方游戏内选项里可切 “Bot plays this run”；默认 bot 的对局不写入存档进度 |
| 训练可视化 | 内置 `prnt.dashboard`（标准库 HTTP 服务，默认 :8770）；可看实时训练指标并按步回放对局 | 训练脚本有 W&B／日志；游戏内可看模型玩 |
| 风险 | 很新：2026-11-29 创建，3 stars，2 位贡献者；无权重；作者结果未独立验证；依赖的 jackdaw 已归档 | master 上的新训练器与 v0.2.0 的 bot 观测／动作布局不同，“bot does not play its models yet”；要用新训练器需要自己补部署链路；训练量口径更大 |
| 建议角色 | **主训练配方／自训模型的基础** | **现成基线、演示与兜底**（预热直播、做对照），不是“你自己训练的模型” |

**解读：**
- 两者的白注差距（92.9% vs 94%）在各自采样误差量级附近；PRNT 的金注成绩明显更高（17.7% vs 12%），但两者的评测种子、牌组、版本并非同一套，**不能当作同台严格对比**。
- PRNT 的 4.4M 参数、8 GB 显存门槛、消费级显卡上约 20 小时的训练时间（作者口径）、自带 dashboard 和 BalatroBot live 脚本，和你的 RTX 5080 16 GB、单机 Windows、B 站直播需求非常贴合。它的最大不确定性是“太新、无发布权重、只有作者自报数字”。
- AnteZero 有实际可下载权重和已经接入官方游戏的 mod，能最快让“官方游戏 + live 画面”的先导演示跑起来，也可作为后续自训模型的对照标准；但长期训练／新模型部署路径目前不如 PRNT 清晰。

### 3.3 BalatroBot：官方游戏画面如何被模型操作

[BalatroBot](https://github.com/coder/balatrobot) 是一个 Balatro mod：在游戏进程内加载后启动本地 HTTP 服务，外部程序通过 JSON-RPC 2.0 读取结构化状态并提交动作。README 原话：API 提供 “complete game control, including card selection, shop transactions, blind selection, and state management”。官方[安装文档](https://github.com/coder/balatrobot/blob/main/docs/installation.md)写的要求：

- Steam 版 Balatro **≥ 1.0.1**；
- Lovely Injector **≥ 0.8.0**、Steamodded **≥ 1.0.0-beta-1221a**；
- `uv`（文档版本 ≥ 0.9.21）；
- Windows 的 Mod 路径是 `%AppData%/Balatro/Mods/balatrobot/`；
- 用 `uvx balatrobot serve` 启动，默认地址 `http://127.0.0.1:12346`，可用 `health` 方法验证。

对直播的意义：**模型读取的是结构化游戏状态，不靠屏幕截图或图像识别界面；直播画面仍然是官方 Balatro 客户端本身**，可以用 OBS 直接捕获游戏窗口。它是“官方客户端 + 第三方 mod”，而不是完全无 mod 的原版——需要在直播说明中如实写明。

### 3.4 当前游戏版本与兼容性风险

- jackdaw 的 README 写明它实现的是 **Balatro 1.0.1o** 的规则；BalatroBot 文档要求 ≥ 1.0.1。
- 社区 wiki 资料显示，2026-10 时 Balatro 版本仍为 1.0.1o（Full）。据 2026-09 的媒体报道，LocalThunk 预告 1.1 更新仍在开发、未给出确定发布日期；并计划在 1.1 后保留可选择回旧版的 Steam 1.0 分支，用于兼容旧 mod。[God is a Geek 报道](https://godisageek.com/2026/09/balatro-1-1-update-new-jokers-lunker)、[Yahoo Tech 汇总](https://tech.yahoo.com/gaming/articles/balatro-1-1-details-revealed-134451730.html)
- **含义：在训练和直播开始前要锁定游戏版本，确保 BalatroBot、jackdaw/PRNT 的版本和本机客户端一致；不要中途自动升级。1.1 发布后需等 mod 生态适配，或切到 1.0 旧分支。**

### 3.5 其他路线的证据

**LLM 路线（BalatroLLM + BalatroBench）**
- [BalatroLLM](https://github.com/coder/balatrollm) 用 LLM 读取状态、输出工具调用，经 BalatroBot 执行；[BalatroBench](https://balatrobench.com/) 是公开排行榜。它们证明 LLM 可以玩，但 PRNT README 引用的 BalatroBench 数据里，白注最高的一档约 60%（约 15 局，误差很大），且据其说明没有 LLM 测过金注。相比纯 RL 作者报告的 92%+ 白注，这条路线在“冲高水平”上明显不占优；逐回合 LLM 推理还有延迟、token 成本和本地 16 GB 显存放不下大模型的问题。**不作为主路线。**

**直接连官方客户端训练（Balatron / Balatro-Gym）**
- [Balatron README](https://github.com/jarmstrong158/Balatron) 自述在 8× 游戏速度下持续真实游戏训练约 **5,000 steps/hour**；其展示的训练日志在 814,922 步时 WR 0.0%、平均 Ante 3.1，README 自己称胜率约 0.5% 量级，还在研究如何打过前期。作为对比，PRNT 的模拟器吞吐约 4,200 steps/秒（512 环境、16 线程），即约 1,500 万步/小时——**数量级差距**（两者统计口径不完全相同，但差距足够明确）。Balatron 还记录了高倍速下需要多处本地崩溃补丁、mod 更新会覆盖补丁、Steam helper 内存泄漏等工程问题。
- [Jonathanace/Balatro-Gym](https://github.com/Jonathanace/Balatro-Gym) 演示了用 BalatroBot + HandyBalatro 512× 在真实客户端里训的策略 rollout，但 README 的安装、评估、用法仍写着 Coming soon，最后一次 push 为 2025-12-01。充其量是一个“官方客户端直接当训练环境”的实验方向。
- **如果绝对要求“训练本身必须在官方游戏里进行”，只能走这条慢且不成熟的 R&D 路线；作为冲高水平的主计划，不推荐。** 这也是下面路线方案要你确认的关键取舍。

**独立学术证据**
- arXiv:2610.39049（EXAG 2026）[《Reinforcement Learning for the Game of Balatro: A Fast Simulator and Two-Policy Training Approach》](https://arxiv.org/abs/2610.39049)：用 Rust 模拟器 + 两策略 PPO，约 20.5M 环境步、单块 RTX A5000；首盲通过率 >99%，但**平均最高只到约 3/8 ante**。论文作者也明确说结果只是“可学性”证据、远非掌握游戏。这说明“自己写个简单 PPO 就能通关”不成立，借助强开源配方是务实选择。

---

## 四、本机硬件与训练可行性

### 4.1 只读检查结果（2026-12-19，用户授权）

| 项目 | 结果 |
|---|---|
| GPU | NVIDIA GeForce RTX 5080；`nvidia-smi` 显存总量 16,303 MiB（约 16 GB），检查时空闲 13,821 MiB；驱动 610.88；计算能力 12.0（Blackwell） |
| CPU | AMD Ryzen 9 9950X3D，16 核 / 32 线程 |
| 内存 | 61.6 GB |
| 系统 | Windows 11 Pro，版本 10.0.22000，64 位 |
| 磁盘 | C: 约 53.6 GB 可用；D: 约 350.5 GB；E: 约 1,991 GB；F: 约 6,937 GB |
| 已有工具 | git 2.53.0；Python 3.13.12（miniconda）；uv；Node 20.11.1；wsl 命令存在（未验证发行版） |
| 未发现／缺失 | cargo、rustc；pnpm；Docker；nvcc；cl/link/nmake；标准路径未找到 vswhere（疑似未装 MSVC Build Tools——执行前需核验） |
| 工作目录 | `E:\model`（调研开始时为空） |

### 4.2 与推荐技术栈的匹配

- **显存：** PRNT README 写训练需 NVIDIA GPU ≥ 8 GB；本机 16 GB 满足。AnteZero 的说明也建议 NVIDIA GPU、可在 8 GB 上以 `microbatch_size=512 buf_device=cpu` 跑 d384×8 配置。  
- **CPU：** 32 线程适合运行 512 个 Rust 环境；PRNT 默认用 16 线程，9950X3D 足够。  
- **Python：** PRNT 要求 Python ≥3.12、Rust ≥1.88、uv；本机有 uv 与 Python 3.13，建议用 uv 新建 Python 3.12 项目环境（jackdaw 预编译轮子标注 `cp312-abi3`，PRNT 自己的 Rust 扩展也要编译）。  
- **Rust / 构建工具：** 本机未发现 Rust，也未发现 MSVC `cl/link`。执行时需安装 Rust 1.88+ 与 Visual Studio C++ Build Tools（或采用其它能提供编译链接器的方案）。这是进入执行阶段的第一批安装任务。  
- **PyTorch / Blackwell：** RTX 50 系需要支持 `sm_120` 的 CUDA 版 PyTorch。公开资料显示 PyTorch 2.7.0 首次稳定支持 sm_120、提供 CUDA 12.8 轮子，当前推荐版本更高（[SaladCloud 文档](https://docs.salad.com/container-engine/tutorials/machine-learning/pytorch-rtx5090)）。执行时必须装 cu128+ 轮子并验证 `torch.cuda.is_available()` 与一次小矩阵运算；**不存在“直接默认 pip 装 torch 就能用”的保证**。系统里的 `nvcc` 未找到；但用 PyTorch 预编译轮子通常不需要单独 CUDA Toolkit，只需驱动与新轮子匹配。  
- **磁盘：** C 盘只剩 53.6 GB，不要在 C 盘放大缓存。把 uv 缓存、Rust 工具链、PyTorch 轮子缓存、checkpoint 与日志放到 E 盘（或 D/F）。  
- **同一张卡同时训练 + 官方 Balatro + OBS：** 16 GB 显存预计够（PRNT 的 8 GB 是训练需求上限；Balatro 本身很轻），但尚未实测。建议 OBS 用 CPU x264（9950X3D 有足够核）而不是 NVENC，避免与训练争用显存／编码器；同时监测显存与掉帧，必要时降低训练 `num_envs`。  
- **未验证项：** 本机没有实际跑过 PRNT 或 AnteZero，以上是规格匹配分析，不是性能承诺。

### 4.3 时间量级（按作者口径的粗估，不是承诺）

| 里程碑 | 依据 | 本机粗估 |
|---|---|---|
| PRNT 阶段 1（Red Deck、White Stake，20M 步） | PRNT README 第一阶段命令 | 若按 311M 步 ≈ 20 小时线性缩放，约 1.3 小时纯训练；加上首次安装、测试、评估，实际以半天到 1 天量级准备更稳妥 |
| PRNT 全 6 阶段（311M 步） | 作者：RTX 4060 笔记本约 20 小时，4.4M 参数 | RTX 5080 预期同量级或更快；环境吞吐受 CPU 影响，不能保证比例加速 |
| 评测／调参／重跑 | 评测集可能数千局；live 客户端每局是真实游戏速度 | 另行预留；固定种子整套多牌组评测比训练更慢也属正常 |

---

## 五、路线对比与建议

| 路线 | 高水平潜力 | 本机可行性 | 官方画面直播 | 结论 |
|---|---|---|---|---|
| **A. 纯 RL 模拟器训练（PRNT 配方）＋BalatroBot 驱动官方客户端展示** | 高（作者自报白注 ~93%、金注 ~18%） | 好（16 GB 显存、Rust 环境） | 好：对局是官方客户端实时画面 | **推荐主路线**（须接受“训练在模拟器、官方画面是检查点演示”） |
| B. 只用 AnteZero v0.2.0 权重＋它的 mod | 已有 ~94% 白注、~12% 金注 | 最快；有现成 35.7 MB 权重 | 好：mod 在官方游戏内运行 | **推荐作为第 0 阶段基线／预热演示／兜底**；但不是“自己训练的模型” |
| C. 本地 LLM／VLM 智能体（BalatroLLM 一类） | 目前公开证据白注最高约 60%（小样本），金注无数据 | 16 GB 本地可跑中小模型，但慢、可能仍需 API | 经 BalatroBot 可玩 | 不推荐作为冲高水平主路线 |
| D. 直接拿官方客户端当训练环境（Balatron / Balatro-Gym / HandyBalatro 512×） | 早期研究；直接纯 RL 只有 0.5% 量级或根本无完整结果 | 极慢、需要补丁、文档不全 | 最直接（训练即官方画面） | 仅可作探索性 R&D，不推荐作主计划 |
| E. 复用 daybreak-cr | 不适用：皇室战争 | 私有引擎／读取器／权重不可得，且无许可 | 与 Balatro 无关 | **排除** |

**我的建议：把 PRNT 作为主训练配方；把 AnteZero v0.2.0 作为已发布权重的基线、直播预热与兜底；把 BalatroBot 作为官方游戏画面与评测／展示的桥。** 你的 5080 16 GB 足够开始，真正需要你随后拍板的是路线方案里写的“是否接受模拟器训练＋官方客户端演示”这一取舍，以及先训到哪一档难度。

---

## 六、待核实与风险清单

- **所有胜率均为作者自报**，本次没有独立复现；PRNT 的仓库很新（3 stars、2 位贡献者、无 Release／权重），需要先做小规模复现实验再用结果做承诺。
- **jackdaw 已归档**（2026-12-16 只读），最新 v1.3.0，而 PRNT 锁的是 v0.3.2；长期维护有风险。好在 MIT 许可允许自行 fork／锁定 tag，需在工程上固定版本并留存依赖。
- **PRNT 的 `live_steam` 是否在当下 BalatroBot v1.5.2、你的游戏版本上完全稳定**，需要执行阶段实测；Balatron 的 README 记录了高倍速、mod 更新覆盖补丁等坑。
- **Balatro 1.1 未定档**，更新后可能影响 BalatroBot／规则模拟器；要先锁版本、备份存档，等适配或切旧分支。
- **B 站合规**：须完成实名认证、年满 18、账号正常；直播 AI 生成内容必须在直播间显著标识；政府《人工智能生成合成内容标识办法》第十条要求用户主动声明并使用平台标识功能；平台的 AI 标识入口要按最新规则使用。详见[路线方案](./balatro-training-livestream-roadmap.md)。
- **游戏版权／平台**：Balatro 是商业游戏，需自购；这些项目均为粉丝作品，与 LocalThunk／Playstack 无关联，也不应拿模型去多人游戏或竞技环境作弊。AnteZero 默认不把 bot 对局写入进度。
- **硬件并发**：训练、官方游戏、OBS 同机争用 GPU/CPU 的实际表现未验证；先做短时压测再安排长直播。
- **数据隔离**：直播时用窗口采集只抓游戏画面，避免泄露桌面通知、账号、推流码等隐私信息。

---

## 七、主要来源（按调研引用）

**daybreak-cr**
- 仓库主页：https://github.com/Jason-XII/daybreak-cr
- README（Clash Royale imitation learning）：https://github.com/Jason-XII/daybreak-cr/blob/main/README.md
- TRAINING.md：https://github.com/Jason-XII/daybreak-cr/blob/main/docs/TRAINING.md
- GAME_INTEGRATION.md：https://github.com/Jason-XII/daybreak-cr/blob/main/docs/GAME_INTEGRATION.md
- Issue #20（引擎／权重不可得）：https://github.com/Jason-XII/daybreak-cr/issues/20
- Issue #21（回放不分享）：https://github.com/Jason-XII/daybreak-cr/issues/21
- Issue #22（权重与数据不分享）：https://github.com/Jason-XII/daybreak-cr/issues/22
- GitHub API 元数据（stars/forks/license/releases 等，2026-12-19 查询）：https://api.github.com/repos/Jason-XII/daybreak-cr

**Balatro 生态**
- BalatroBot：https://github.com/coder/balatrobot ｜ 安装文档：https://github.com/coder/balatrobot/blob/main/docs/installation.md
- jackdaw-balatro：https://github.com/TylerFlar/jackdaw-balatro ｜ 归档状态见仓库页／GitHub API
- PRNT：https://github.com/njiedev/PRNT ｜ README：https://github.com/njiedev/PRNT/blob/main/README.md
- AnteZero：https://github.com/namecallfilter/antezero ｜ 权重 Release：https://github.com/namecallfilter/antezero/releases/tag/v0.2.0 ｜ agent 说明：https://github.com/namecallfilter/antezero/blob/master/agent/README.md
- BalatroLLM：https://github.com/coder/balatrollm ｜ BalatroBench：https://github.com/coder/balatrobench ｜ 网站：https://balatrobench.com/
- Balatron：https://github.com/jarmstrong158/Balatron
- Jonathanace/Balatro-Gym：https://github.com/Jonathanace/Balatro-Gym
- HandyBalatro：https://github.com/SleepyG11/HandyBalatro
- arXiv:2610.39049（Balatro 快速模拟器 + 两策略 PPO 论文）：https://arxiv.org/abs/2610.39049
- Balatro 1.1 与旧分支的媒体报道：https://godisageek.com/2026/09/balatro-1-1-update-new-jokers-lunker ｜ https://tech.yahoo.com/gaming/articles/balatro-1-1-details-revealed-134451730.html

**直播规则与本机软件资料**
- 《bilibili 主播直播规范 V2.8》（含“关于人工智能的禁止行为”）：https://www.bilibili.com/blackboard/era/wsy0daFjYe5ubS4x.html
- B 站《UP 主开播白皮书》（实名／18+／OBS 步骤等）：https://live.bilibili.com/blackboard/era/u4EPvXpDYUMv7hYJ.html
- 国家网信办等《人工智能生成合成内容标识办法》（2025-09-01 施行）：https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm
- PyTorch 在 RTX 50 系（sm_120，CUDA 12.8+）上的说明：https://docs.salad.com/container-engine/tutorials/machine-learning/pytorch-rtx5090

> 注：所有 GitHub 项目状态、stars、Release、commit 等均为 2026-12-19 查询时快照；项目仍可能更新。本文中带“作者报告／自报”的数字不是我的独立复现结果。

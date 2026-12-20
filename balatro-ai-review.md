# WalterSumbon/balatro-ai 调研：所谓“80% 胜率”核查

- 调研日期：2026-12-19（UTC+8）
- 仓库：[WalterSumbon/balatro-ai](https://github.com/WalterSumbon/balatro-ai)
- 本地 clone：`E:\model\refs\balatro-ai`，HEAD `c2565fe`（2026-12-15，当前 main；v0.3.1 于 2026-12-13 发布）
- 本地审查同时查了：完整 README（当前/历史 5 个 commit）、releases、issue、模型配置与权重、`inference_example.py` 实测加载

## 结论（先说重点）

1. **仓库里没有找到“80% 实测胜率”的出处。** 当前 README、全部 5 个 commit 的历史 README、releases、issue 中都没有 80% 这个数字。
2. **仓库历史上确实写过一组更高的胜率，但不是 80%、也不是当前模型、也不是全 15 牌组**：v0.1.0 / v0.2.0 的旧 README 写过 **Red Deck**，v4 检查点（training update **11800**）在“训练环境评测”中 **White 96.88%、Gold 62.11%（512 局）**。这组表在 v0.3.0 的 README 里**被删除**了。
3. **当前 U33550 模型（全 15 副牌 × 8 赌注）没有公布任何实测胜率数字。** 当前 README 反而明确说：胜率预测头的**校准尚未评估**；能做到的验证只是 120 种牌组×赌注组合的无窗口首手推理/选盲注执行，以及一局 Plasma 牌组金注跑完。
4. **“80%”最可能来自游戏里显示的“预计通关率”**：这是模型自己的胜率预测头输出的值，**不是实测通关率**。我本地跑通 `inference_example.py`，示例输出中确有 `win_probability: 0.5121`；README 明说这个预测未经校准。它完全可能在某个有利局面显示 80%，但这不能当作“模型 80% 胜率”。
5. 有一个**尚未解决的开放 issue**（#1，2026-12-18）指 v0.3.1 的“出牌估分”会泄漏背面手牌的身份：40 组对照中 32 组估分变化、5 组最终动作变化。若属实，会影响任何包含背面手牌的胜率统计；这不是小事。作者尚未回复。
6. 项目很新、源码只放**推理**，**没有训练/评测脚本、种子、评测日志**；GitHub 只有 2 star、0 fork；仓库没有 license（只带了 Jackdaw 的 license 文件）。因此无法从仓库独立复现那组胜率数字。

## 1. 仓库当前宣称了什么

[当前 README](https://github.com/WalterSumbon/balatro-ai/blob/main/README.zh-CN.md)/[英文版](https://github.com/WalterSumbon/balatro-ai/blob/main/README.md)：

- 支持原版 15 个牌组、8 个注级（White–Gold）；
- 手动/托管模式显示当前局面的“预计通关率”；
- 当前模型 **U33550，BF16 EMA 权重**；
- **胜率头预测准确度尚未单独评测**；
- 无窗口测试：Steam 版 Lua 代码下，120 种牌组×注级组合的盲注选择、首手推理、首手执行；另有一局 Gold Stake **Plasma Deck** 通关；
- 图形界面完整安装/其他平台仍待验证。
- 仓库还提供了 BalatroBot + Jackdaw 的实机桥接（`RedDeckAI/`），可以接管官方客户端的建议/自动操作。

**没有任何“实测综合胜率”表格。**

## 2. 旧版本写过什么（96.88% / 62.11%，不是 80%）

v0.1.0 的 [英文 README](https://github.com/WalterSumbon/balatro-ai/blob/7e85f60/README.en.md) 和 v0.2.0 的 [commit 3862563 的 README](https://github.com/WalterSumbon/balatro-ai/blob/3862563/README.en.md) 有：

| Red Deck stake | v4 training-environment evaluation win rate |
|---|---:|
| White | 96.88% |
| Gold | 62.11% across 512 runs |

- 当时权重：**training update 11800**，v4 FP16（v0.1.0 release notes）/ 后 v0.2.0 也声称 v4 FP16。
- 自述是 **“v4 training-environment evaluation win rate”**：训练/仿真环境评测，不是官方客户端实测。
- 另有验证：`REDAIV4` 种子在 Steam 游戏 Lua 无窗口环境中 White 259 步、Gold 336 步通关；595 个决策点、954 次逐牌预览与训练引擎特征一致。
- **没有给种子集、没有给置信区间、没有评测代码、没有逐牌组数据、没有对手/隐藏信息说明**；而且这组数字是旧检查点的 Red Deck。
- v0.3.0（[commit 580b8d6](https://github.com/WalterSumbon/balatro-ai/blob/580b8d6/README.en.md)）换成 U33550/全 15 牌组后，**胜率表被直接删掉**，只保留“预测头未校准”的说明。这个变化很能说明作者自己对“原来那组胜率能否推及当前模型”也没有给出证据。

> 81.25% 之类的中间数字在仓库里也没出现；目前唯一可查的旧实测类数字是上面的 96.88% / 62.11%。

## 3. 权重与模型规模（我本地验证）

- `balatro_v4_mod_bundle/model_config.json`：`BalatroV4PointerNet`，d_model 256、6 层、4 头、d_ff 704、128-bin value head、23 种动作类型、299 个 center key；`checkpoint_info.source_update=33550`、`weights="EMA BF16"`、`win_prob_head=true`。
- 我用本机 Python 直接用 `torch.load(..., weights_only=True)` 读取 `model_ema.pt`：**6,083,747 个参数**（132 个 state dict 键），文件 12,211,077 字节。
- 运行 `balatro_v4_mod_bundle/inference_example.py` 成功（不需要 Jackdaw）：`Loaded BalatroV4PointerNet successfully on CPU!`；示例输出 `win_probability: 0.5121068`、`value: 2.3644`、平均 CPU 延迟 3.90 ms/step。说明权重和推理代码可加载；但示例是构造的观察，不是评测。
- 引擎要从 [Jackdaw pin `8a26e59…`](https://github.com/WalterSumbon/balatro-ai/blob/main/RedDeckAI/launch.py) 重新 clone 并 patch 后编译；我未做独立胜率复测，因为仓库没有训练/评测 harness，而且这属于重新搭评测流程，不是简单跑个脚本。

## 4. 关键隐患：背面手牌信息可能泄漏（开放 issue）

[Issue #1：v0.3.1 的出牌估分可能暴露背面手牌信息](https://github.com/WalterSumbon/balatro-ai/issues/1)（2026-12-18，仍 open，0 回复）：

- 报告者的对照实验：把一张背面手牌与牌堆里一张未公开牌互换，保持可见信息、未见牌构成、模型常规输入和合法动作相同；
- **40 组中 32 组出牌估分变化，5 组最终出牌改变**；
- 仅屏蔽计分预览后，40 组最终出牌全部一致；
- 具体例子：同一暗牌位置，背面 A♠ 时单出预览 910 分，换成 8♠ 时 805 分；
- 报告中怀疑原因是 `RedDeckAI/red_deck.rs` 的出牌预览在真实局面副本上结算，固定了随机判定，但**没有隐藏副本中已有的暗牌身份**。

这不是我复现的（我只读了 issue 和代码仓库），但它是具体可检验的指控。若成立：

- 模型在某些带暗牌的 Boss/牌局里能看到本不该看到的信息；
- 会高估实际表现，尤其是用到了暗牌的局面；任何“80%/96.88%”的实测口径都需要先排查这个泄漏。
- 作者 12-18 后未在该 issue 回复。

## 5. 和我们 PRNT 的关系/对比

- 这是**独立项目**：不是 PRNT，也不是 AnteZero；有自己的网络结构、Jackdaw 定制 pin、训练与推理方案（`BalatroV4PointerNet` vs 我们 PRNT 的 `BalatroEntityNet` 4.43M 参数）。
- 我们当前的 PRNT 阶段 4 `latest.pt` raw（正式 FINAL-3000）：全 15 牌组 **白注 78.53% / 金注 7.63%**；`best.pt` EMA **79.67% / 7.97%**。其中 Red Deck 我们阶段 4 是 **白 83% / 金 5%**。
- 若旧版 **Red Deck 96.88% / 62.11%** 是真的，那它在红牌组尤其是金注上远比我们当前阶段 4 强（但它是旧 v4/update 11800、训练环境评测、不是全牌组）；若是“全 15 牌组 80% 白注”，则是另一个量级、需要评测证据。**目前两者都不是可直接核实的数字。**
- 因此：**不建议只凭“80%”的说法就把它当作已验证的更强模型来替换 PRNT**；可以作为“值得隔离复测的候选”。

## 6. 如果要用/验证，建议的下一步

1. 在**独立 venv / 独立目录**安装 `balatro-ai`（它会 clone Jackdaw pin + 编译，不能碰 `E:\model\PRNT\.venv`），先跑 `inference_example.py` 和 120 组合 smoke；
2. 先复核 issue #1 的暗牌泄漏；修掉或限定到无暗牌种子的评测，再谈胜率；
3. 用与 PRNT 相同的 FINAL-3000 held-out 种子，跑 **15 牌组 × 白注 100 局 / 金注 200 局** 的完整矩阵；要拿“综合胜率”就把每副牌的 n、胜局数、置信区间一起公开；
4. 如果数字真的高（例如 Gold 红牌组接近 62%），再考虑在直播中接入——但它用的是 `RedDeckAI` 自己的实机桥接（BalatroBot+jackdaw live），和我们的 PRNT `live_steam` 是两套管线，不能直接互套。
5. 另外先确认仓库**没有 license**；若要二次分发/改代码，需要联系作者。

## 7. 证据链接

- 仓库与当前 README：[GitHub](https://github.com/WalterSumbon/balatro-ai) ｜ [README.zh-CN](https://github.com/WalterSumbon/balatro-ai/blob/main/README.zh-CN.md)
- 历史胜率表：[v0.1.0 README.en](https://github.com/WalterSumbon/balatro-ai/blob/7e85f60/README.en.md) ｜ [commit 3862563 README.en](https://github.com/WalterSumbon/balatro-ai/blob/3862563/README.en.md) ｜ [v0.3.0 README.en](https://github.com/WalterSumbon/balatro-ai/blob/580b8d6/README.en.md)（胜率表已删）
- Releases：[v0.1.0](https://github.com/WalterSumbon/balatro-ai/releases/tag/v0.1.0) ｜ [v0.2.0](https://github.com/WalterSumbon/balatro-ai/releases/tag/v0.2.0) ｜ [v0.3.0](https://github.com/WalterSumbon/balatro-ai/releases/tag/v0.3.0) ｜ [v0.3.1](https://github.com/WalterSumbon/balatro-ai/releases/tag/v0.3.1)
- 暗牌泄漏 issue：[#1](https://github.com/WalterSumbon/balatro-ai/issues/1)
- 模型配置：[model_config.json](https://github.com/WalterSumbon/balatro-ai/blob/main/balatro_v4_mod_bundle/model_config.json)
- 本地 clone：`E:\model\refs\balatro-ai`；推理实测日志：`E:\model\logs\balatro-ai-inference-example.log`

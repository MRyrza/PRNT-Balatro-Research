# Model checkpoints — GitHub Release v1.0.0

模型权重以 **GitHub Release 资产**发布（不放进 Git 树，避免仓库膨胀）：<https://github.com/MRyrza/PRNT-Balatro-Research/releases/tag/v1.0.0>

发布文件共 11 个，合计约 **614.9 MB**。它们是实验机 `E:\model` 上对应 run 的原始 `best.pt` / `latest.pt`，保留 PRNT 原格式（含优化器状态等，约 55.9 MB/个）。

| Release 资产 | 实验路径 | 大小 | SHA-256 |
|---|---|---:|---|
| `stage1_best.pt` | `PRNT/runs/stage1/best.pt` | 55.9 MB | `e8cdfa54324b658d56b2224982fec883000418e9d201980a1f84ebeff6826718` |
| `stage1_latest.pt` | `PRNT/runs/stage1/latest.pt` | 55.9 MB | `95efb54cb43693aa1c056b9bd2007156c5b84c660022f7bdd893c0d14cfce120` |
| `stage2_best.pt` | `PRNT/runs/stage2/best.pt` | 55.9 MB | `3c5ea8c2e47725d8ccc2ecb03eb0c88b7241f53e7f3a07fba9a2da48b2578adc` |
| `stage2_latest.pt` | `PRNT/runs/stage2/latest.pt` | 55.9 MB | `35af7d5677bd8df3ea9293d37d5f5a8790ed0a17acce9548438cdb3705703f5e` |
| `stage3_best.pt` | `PRNT/runs/stage3/best.pt` | 55.9 MB | `e323392d88e11d82529d52bd04f7b5f7a94fb24d0362f6422e6f09e094e8e1bd` |
| `stage3_latest.pt` | `PRNT/runs/stage3/latest.pt` | 55.9 MB | `0dc0169ba155adc07d6bad55d96753ac03a8f429d4923c4657dd55ef00052ac3` |
| `stage4_best.pt` | `PRNT/runs/stage4/best.pt` | 55.9 MB | `5d49464cb4f769c7cfa325e318cd7a8e637197db86ecf568ab01e5fc27b38c72` |
| `stage4_latest.pt` | `PRNT/runs/stage4/latest.pt` | 55.9 MB | `51a5af235168a12c0ae33b6a376f580a79dcae2b99b3b124d9248390e61f16c0` |
| `blue_gold1_best.pt` | `PRNT/runs/blue_gold1/best.pt` | 55.9 MB | `538a52b48b4d0c0ccb45f0830fa357f6adbe6f14b19795471dc3577a7495dd50` |
| `blue_gold1_latest.pt` | `PRNT/runs/blue_gold1/latest.pt` | 55.9 MB | `16cfe8f0a4fc703e51ce2d6d07529fec20ca97bb38e62177b1e4266ac8283c2b` |
| `demo-ckpt-10.49M.pt` | `runs/demo-ckpt-10.49M.pt` | 55.9 MB | `b16174e0f6b55c69b7013b4298ef3947d85a15b3bf265b9752d7051b209f4227` |

## 说明

- `best.pt`：训练中按 DEV 选择出的最佳 checkpoint；`latest.pt`：该 run 最后一步。各阶段所选步数见 [README.md](README.md) 与 [execution-report.md](execution-report.md)。
- `stage1` = Red/White 起点；`stage2` / `stage3` / `stage4` 为全 15 牌组、逐步加入高赌注；`blue_gold1` 是从 stage4 `best.pt` 起步的 Blue Deck × Gold Stake 专训（175,046,656 步）。
- `demo-ckpt-10.49M.pt` 是阶段 1 update 160 的早期 demo checkpoint（`runs/` 下曾用于官方客户端联调）。
- 验证：`Get-FileHash -Algorithm SHA256 <file>`（PowerShell）或 `sha256sum <file>`。如果重新下载后哈希一致，即与已评测的权重相同。
- **未包含**：Qwen2.5-1.5B-Instruct 权重（第三方模型，仅用于 L1 试验）与完整 PRNT 源码（从 <https://github.com/njiedev/PRNT> commit `e10c2ec` 获取）。
- 实验代码/配置见仓库 `tools/`、`PRNT/runs/*/config.json`；原始评测结果见 `runs/`。

## 重新加载

这些 `.pt` 的格式是 PRNT 训练/评测脚本的 checkpoint（字典中包含 `model`、`ema`、`model_config`、`global_step`、`update_idx` 等字段）。按 [execution-report.md](execution-report.md) 准备好 PRNT 环境后，把对应文件放到 `PRNT/runs/<run>/<best|latest>.pt`，或直接用 `--checkpoint` 指向下载的 `.pt` 文件。

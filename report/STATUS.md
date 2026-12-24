# STATUS

**当前阶段**：交付收口完成 — 后训练四条路线（SFT / DPO / 拒绝采样 / GRPO）结论定稿；单步校准集、同族/跨族留出集、0/20/40 步消融与奖励消融全部跑完；生成 Benchmark 30 题与真实仓库 pilot 10 题均通过 `check-tasks`（pilot 30B direct 8/10）
**最近更新**：2026-12-23
**定位**：唯一状态文件（原 `STATUS.md` + `PLAN.md` 合并）。只记当前状态、剩余待办、约束与测试；结论、数据、证据、复现路径一律在周报，已完成任务索引见 [W3 附录 C](report/REPORT-W3.md)。

## 阶段口径

W1–W3 已闭环（结论见周报）。**当前进入 W4 = VARE-CM（认知记忆）**，执行计划见 [plan.txt](plan.txt)，阶段状态与协议见 [VARE_CM_STATUS.md](VARE_CM_STATUS.md)，复用映射见 [REUSE_MAP.md](REUSE_MAP.md)，任务族定义见 [TAXONOMY](benchmark/memory/TAXONOMY.md)；产物落 `experiments/`、报告写 `report/REPORT-W4.md`。P2-11 / P2-12 / P2-13 是 W3 遗留支线，在 W4 中的归属：P2-11 并入 W7 检索消融（同时作为 Memory Retriever 地基），P2-12 / P2-13 作为 W4 的适用性控制与跨模型复核支线。


## 当前状态

主线已完成并归档：四策略矩阵与强模型对照 → [W1](report/REPORT-W1.md) / [W2](report/REPORT-W2.md)；后训练、单步题集、GRPO 泛化与奖励消融 → [W3](report/REPORT-W3.md) §2–§5；Benchmark 生成与 pilot → W3 §6；已知局限 → W3 §8.1。

**核心结论**：3B + 单步修复形态下，20 步 GRPO 学不到可迁移的修复模式（W3 §5.13）。数据量/族覆盖（§5.10–§5.11）与奖励形状（§5.12）三个方向逐一排除后，瓶颈落在模型能力上限与实验信噪比：同配置两次训练同族差 0.08，大于任何方法差异。

**归档**：本地 7 个 adapter（含 `grpo-step20-15t` / `grpo-step20-sparse`）、本轮 12 份单步评测产物在 `experiments/20261222-*`，见 [adapters/MANIFEST.md](adapters/MANIFEST.md)。

无阻塞。

## 待办

| ID | 任务 | 验收 | 状态 |
| --- | --- | --- | --- |
| P2-11 | Context Engineering：Naive / BM25 / Agentic / Repository-aware 检索消融，统一上下文 Token 预算 | 召回率、成功率、Token、成本四维对比 | 待启动（本地可做，不占 GPU） |
| P2-12 | Adaptive Compute：何时 Verify / Retry / Rollback / Escalate / Stop | 固定预算下成功率与成本不劣于静态策略 | 待启动 |
| P2-13 | 跨模型泛化：不同规模模型同 Benchmark 的策略收益与能力关系 | 至少 3 个规模档配对 | 待启动（同时是验证「能力上限」假设的路径，需 7B 与 ≥3 seed） |

## 约束

- 繁重长时任务走 Vanda/Atlas，本地只做 mock 冒烟与单题抽查；集群作业一律 `qsub -q auto_free` 路由（`gpu` 队列已改为 `from_route_only`）。
- 训练资源不足时缩小模型与任务规模，并记录降级原因。
- 不用测试集调参；不伪造结果；失败实验保留原始记录。
- 预算超支是正常终止状态（`max(0, ...)` 夹断 + 单独记 overrun），不抛异常；单任务异常不中断整批。
- 训练/验证/测试按任务来源隔离，隐藏测试永不落入工作区。
- 暂停扩大 SFT/DPO 规模、暂停生成相似单函数题、暂停调 prompt/温度；GRPO 不再单纯加训练步数（0/20/40 步已证明 40 步更差），也不再靠加题量或换奖励形状推进。

## 阶段门槛

- 轨迹数据质量未抽查通过不启动 SFT；偏好对不一致不启动 DPO；奖励不可验证不启动 GRPO。
- 生成 Benchmark 未独立验证不纳入最终测试集。
- 单步题面未给验收契约前，不基于恒错题下「模型能力不足」的结论。

## 测试

```
本地快子集：pytest tests/test_cli.py tests/test_grpo.py tests/test_step_eval.py → 25 passed
Vanda 全量（scripts/test_vanda.pbs，~/vare2 + ~/vare_py）：作业 1820621 rc=0，279 项 1 skip，耗时 2m25s
```

本地不完跑全量的原因：`test_benchmark.py`（逐题起 pytest 子进程）、`test_generate.py`（变异校验）、`test_strategy.py`（真实沙箱回合）在 Windows 上单个文件就要十几分钟，超过本地 15 分钟阈值后统一提交 Vanda 验证。本地改为只跑与改动面相关、1 分钟内出结果的子集。

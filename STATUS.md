# STATUS

**当前阶段**：交付收口完成 — 后训练四条路线（SFT / DPO / 拒绝采样 / GRPO）结论定稿；单步校准集 + 留出集 + 0/20/40 步消融跑完；生成 Benchmark 30 题与真实仓库 pilot 10 题均通过 `check-tasks`，pilot 30B direct 8/10；4 条失败轨迹（W3 §5.7）与 GRPO 泛化结构分析（W3 §5.8）已归档；6 道恒错题补契约后重评（W3 §5.9）为 5/6 题 0.05→1.00，但训练集被推到 0.986 饱和；随后按 P2-16 方向 2 重建训练集为 5 族 × 3 档 15 题并校准（W3 §5.10）：base pass@1 0.44 / mean 0.744，区分度与分层奖励恢复
**最近更新**：2026-12-21
**定位**：只记当前状态、阻塞与下一步。结论、数据、局限见周报；任务与验收见 [PLAN.md](PLAN.md)；用法与口径见 [README.md](README.md)。

## 结论与局限

全部归档，不在本文件重复：

- 四策略矩阵、强模型对照 → [REPORT-W1.md](report/REPORT-W1.md)、[REPORT-W2.md](report/REPORT-W2.md)
- SFT / DPO / 采样诊断 / GRPO / 单步集 / Benchmark 生成 / pilot → [REPORT-W3.md](report/REPORT-W3.md)
- 已知局限 → W3 §8.1；失败归因 → W3 §5.5、§6.1；工程坑 → W3 §7

## 阻塞

无本地阻塞。P2-15 重评已完成（Vanda 作业 1799208–1799213，W3 §5.9）：题面契约救回 5/6 道恒错题，但同时把训练集推成饱和题（base 0.986、13/14 题恒 1.00）。P2-16 方向 2 已执行并两轮校准（作业 1799903 / 1809582，W3 §5.10）：训练集 5 族 × 3 档 15 题 + 同族留出 5 题 + legacy 7 题；返修 `snake_case`（降档）与 `merge_ranges`（改双语义契约）后，base pass@1 0.40、mean_score 0.7414，D2 4/5、D3 5/5 题落在 0.2–0.8，无死题无饱和；temp 1.0 复测确认 14/15 题有组内方差（std 0.116–0.380），GRPO 梯度前提达成。遗留判据问题已解决：temp 1.0 复测（作业 1809945）显示无方差题从 6 道降到 1 道（仅 `ellipsis_truncate`），其余 14 题 std 0.116–0.380，GRPO 训练前提达成。SFT-fix-e10 / DPO 权重与 6 份历史矩阵报告已归档本地，见 [adapters/MANIFEST.md](adapters/MANIFEST.md)。

## 下一步

见 [PLAN.md](PLAN.md) 待办表：GRPO 20 步重训 + 同族/跨族双留出评测 → P2-16 方向 3 奖励形状 → P2-11 离线检索消融（本地）→ P2-12 → P2-13。

## 测试

```
pytest → 276 项，275 通过 + 1 skip（Docker daemon 不可用的容器用例）
Vanda 作业 1799408（scripts/test_vanda.pbs，~/vare2 + ~/vare_py）rc=0，耗时 2m47s
```

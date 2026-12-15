# STATUS

**当前阶段**：交付收口完成 — 后训练四条路线（SFT / DPO / 拒绝采样 / GRPO）结论定稿；单步校准集 + 留出集 + 0/20/40 步消融跑完；生成 Benchmark 30 题与真实仓库 pilot 10 题均通过 `check-tasks`，pilot 30B direct 8/10
**最近更新**：2026-12-15
**定位**：只记当前状态、阻塞与下一步。结论、数据、局限见周报；任务与验收见 [PLAN.md](PLAN.md)；用法与口径见 [README.md](README.md)。

## 结论与局限

全部归档，不在本文件重复：

- 四策略矩阵、强模型对照 → [REPORT-W1.md](report/REPORT-W1.md)、[REPORT-W2.md](report/REPORT-W2.md)
- SFT / DPO / 采样诊断 / GRPO / 单步集 / Benchmark 生成 / pilot → [REPORT-W3.md](report/REPORT-W3.md)
- 已知局限 → W3 §8.1；失败归因 → W3 §5.5、§6.1；工程坑 → W3 §7

## 阻塞

无。2026-12-15 集群恢复后，SFT-fix-e10 / DPO 权重与 6 份历史矩阵报告已归档本地，见 [adapters/MANIFEST.md](adapters/MANIFEST.md)。

## 下一步

见 [PLAN.md](PLAN.md) 待办表，顺序 P3-16 → P2-15 → P2-11 → P2-12 → P2-13 → P2-16。

## 测试

```
pytest → 216 项通过，1 skip（Docker daemon 不可用的容器用例）
```

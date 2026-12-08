# STATUS

**当前阶段**：W1 Day 6（基线实验）——等待真实模型凭据
**当前任务**：W1-09 端到端基线运行
**最近更新**：2026-12-08

## 各日结论

| Day | 交付 | 证据 |
| --- | --- | --- |
| 1 | 脚手架、统一配置、密钥分离、`doctor` | `tests/test_config.py`、`tests/test_cli.py` |
| 2 | OpenAI 兼容适配器、四工具与参数/边界校验 | `tests/test_model.py`、`tests/test_tools.py` |
| 3 | Agent Loop、四类终止、轨迹落盘、CLI `run` | `tests/test_loop.py` |
| 4 | git 隔离工作区、差异记录、pytest 解析、隐藏测试隔离 | `tests/test_sandbox.py`、`tests/test_verifier.py` |
| 5 | 10 任务 benchmark、指标汇总、`run --task` / `evaluate` | `tests/test_benchmark.py`、`tests/test_harness.py`、`tests/test_metrics.py` |

### Day 5 细节

- `benchmark/manifest.json` + `benchmark/tasks/task_001..010`：每任务含 `task.json`、`repo/`（公开测试）、`hidden_tests/`、`solution/`（参考解，Agent 不可见）
- 覆盖类型：bug 修复（001/002/007/009）、函数实现（003/004/005）、类实现（008）、跨文件（006/010）
- 任务可解性由测试自动验证：初始公开测试必须失败，套用参考解后公开 + 隐藏测试必须全部通过
- `vare/runner/harness.py`：`run_task` / `run_suite`，串起沙箱 → Loop → diff → 公开/隐藏验证 → 清理
- `vare/evaluation/metrics.py`：`TaskOutcome` / `SuiteReport` / `summarize`，`evaluate` 落 `experiments/<时间戳>-<suite>/report.json`
- CLI：`run --task/--goal/--mock/--keep`、`evaluate --suite/--tasks/--keep`
- 每次运行额外落 `logs/<run_id>/config.json`（生效配置快照，密钥只存存在标记）

## 测试结果

```
pytest  →  106 passed（3m29s，含 10 任务 × 初始失败/参考解通过校验）
```

## 实验产物

- `experiments/`：暂无正式基线（Day 6 待跑）
- `logs/`：仓库内无正式轨迹
- 累计付费调用：0，预算消耗 0

## 阻塞问题

- **Day 6 需要真实模型凭据**：OpenAI 兼容的 `base_url` + 模型名 + `VARE_API_KEY`，以及本次基线的费用上限确认
- 未提供前，只能用 `--mock` 做机制验证，不能产出真实 Task Success Rate

## 下一步

1. 拿凭据后 `configs/` 加一份基线配置，先单任务 `run --task task_001` 冒烟
2. 跑 `evaluate --suite w1`，记录每任务成败、失败原因、Token/延迟/成本
3. 检查轨迹完整性、测试隔离、环境稳定性，修基础设施 bug 并重跑
4. Day 7：全新环境复现、README 校验、W1 报告与失败案例

# STATUS

**当前阶段**：W1 已完成（Day 1–7 全部交付），下一步进入 W2
**最近更新**：2026-12-08

## W1 结论

基线：`nvidia/nemotron-3.5-lightning-30b-a3b`（NIM 免费额度）× `w1` 10 任务 → **10/10 成功，无效工具调用 0/58，总 117126 Token，平均 6.6 步、24.5s，费用 $0**。

报告与失败分析见 [REPORT-W1.md](REPORT-W1.md)，原始数据在 `experiments/20261208-195845-w1/report.json` 与 `logs/<run_id>/`。

## 各日交付

| Day | 交付 |
| --- | --- |
| 1 | 脚手架、统一配置、密钥分离、`doctor` |
| 2 | OpenAI 兼容适配器（重试/超时/用量）、四工具与参数/边界校验 |
| 3 | Agent Loop、四类终止、JSONL 轨迹、`run` |
| 4 | git 隔离工作区、diff/reset、pytest 解析、隐藏测试隔离 |
| 5 | 10 任务 benchmark + 参考解校验、指标汇总、`run --task` / `evaluate` |
| 6 | 真实模型基线、4 处基础设施缺陷修复并重验、轨迹完整性核查 |
| 7 | 清理、补齐测试（108 项全绿）、复现验证、README 与 W1 报告 |

## 测试结果

```
pytest  →  108 passed（含 10 任务初始失败/参考解通过的自动校验）
```

## 关键缺陷记录

1. `run_tests` 未指定目标 → pytest 逃逸到宿主 `pyproject.toml` 的 `testpaths`，单步 732s；已修为显式 `--rootdir` + `.` + 清 `PYTEST_ADDOPTS`
2. Windows 只读 git 对象导致工作区清理失败；已修为 chmod 重试
3. `__pycache__` 混入改动记录；已修为沙箱注入 `.gitignore`
4. 模型超时×重试放大延迟；已修为 60s 超时、2 次重试、配置化 `model.max_retries`

## 已知局限

- **成功率触顶 1.00**：任务对当前模型过易，W2 的 Direct/Retry/Verifier/Recovery 配对实验会失去区分度，必须先补难度或做上限探测
- 延迟方差来自 NIM 免费档（task_003 单次 143s），延迟结论需 3 次重复取中位数
- 无 Docker，隔离靠 git 基线副本 + 工具路径边界，不是内核级沙箱

## 下一步（W2）

1. 扩充更硬任务（多文件、长链路、需理解既有测试意图），把成功率压到 0.2–0.7
2. Verifier 反馈驱动 Retry、测试退化检测、git rollback、失败重诊断
3. 统一评测器输出四组配对结果 + 失败分类（基础设施故障与模型能力失败分开计）

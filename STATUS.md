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

## 已知局限与待办

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P0 | 隔离安全性不足 | 现为受限执行环境：git 副本 + 路径白名单 + 受限子进程，无内核级文件系统/网络/系统调用/CPU 内存隔离。仅适合自有受控任务；不可信代码需容器后端（Docker CLI 目前不在 PATH） |
| P1 | 评测重复不足 | 只有一轮 10 任务；NIM 曾出现单次 143s 延迟异常，关键对照需重复 3 次并报中位数与波动范围 |
| P1 | 文档不一致 | 已修：PLAN.md 与 STATUS.md 对齐，Day 4 标注为受限执行环境，plan-1.md 已并入 PLAN-W2.md |

- **成功率触顶 1.00**：任务对当前模型过易，Direct/Retry/Verifier/Recovery 四组会全部 1.00，必须先补难度

## 下一步（W2，见 [PLAN-W2.md](PLAN-W2.md)）

1. 扩充 Benchmark：新增 15–20 个更难任务（跨文件、复杂依赖、连续测试失败、长链路），成功率目标 0.2–0.7
2. 四组对照：Direct / Retry / Verifier / Verifier + Recovery，同模型同预算
3. Recovery 组件：测试退化检测、git rollback、错误重诊断
4. 统一评测器 + 每组重复 3 次，报告中位数与波动范围
5. 失败案例库与配对实验报告，基础设施故障与模型能力失败分开统计

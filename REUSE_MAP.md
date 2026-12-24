# REUSE_MAP — W4 / VARE-CM 复用映射（P0-03）

原则：记忆层只做「读什么进上下文 / 写什么进记忆库」，**不改 Agent Loop、Verifier、预算与沙箱语义**。下表左列是现有实现，右列是 W4 的接入方式与改动量。

| 现有模块 | 在 W4 中的作用 | 改动 |
| --- | --- | --- |
| [vare/config.py](../vare/config.py) `Budget` / `ModelConfig` | 记忆 Token、检索调用、重放验证全部计入同一份预算 | 无破坏性改动：新增计数字段由 Memory Controller 读取后回写；不新增第二套预算 |
| [vare/runner/harness.py](../vare/runner/harness.py) `run_suite` | 任务序列执行的外层；W4 序列器在其上包一层（任务间持久化记忆） | 只加前后钩子（`--memory-config`），不改单任务语义 |
| [vare/runner/verifier.py](../vare/runner/verifier.py) + `runner/task.py` | 证据来源：公开测试摘要、隐藏测试 rc/passed/failed | 只读；证据引用格式 `run_id:测试节点::用例名` |
| [vare/runner/sandbox.py](../vare/runner/sandbox.py) | 工作区快照、git 基线 | 无改动（记忆快照独立存在 `experiments/memory/snapshots/`） |
| [vare/execution.py](../vare/execution.py)（Docker 后端） | 重放验证（P3-05）跑在隔离容器里，避免宿主污染 | 无改动，复用现有 `sandbox_backend=docker` |
| [vare/agent/loop.py](../vare/agent/loop.py) | 记忆注入点：system/goal 后追加 memory block | 仅在 prompt 组装处插入渲染函数，工具集与步数逻辑不动 |
| [vare/agent/model.py](../vare/agent/model.py) | 429 退避与重试 | 无改动；记忆构建调模型时同样受 2 并发限制 |
| [vare/eval/step.py](../vare/eval/step.py) | 单步评测器，可直接用作「重放验证」的判定器 | 无改动 |
| [vare/trace.py](../vare/trace.py) + `logs/*/trajectory.jsonl` | Episodic Memory 的唯一来源（含工具调用、diff、测试结果） | 只读；解析逻辑复用 `vare/data/dataset.py` 的还原函数 |
| [vare/evaluation/metrics.py](../vare/evaluation/metrics.py) | 成功率、Token、成本口径统一 | 复用；新增 Negative Transfer Rate 等记忆指标在同一模块内扩展 |
| `experiments/*/report.json` | 逐任务成败与成本回溯 | 无改动；W4 产物落 `experiments/<ts>-w4-*` |

## 新增（W4 自己实现的）

`vare/memory/schemas.py`（P0-05，已完成）→ 后续 `store.py` / `retriever.py` / `controller.py` / `evidence.py` / `snapshot.py`，见 plan.txt 六。

## 明确不做

- 不复制一套 BM25：检索栈与 W7/P2-11 共用（plan.txt 2.3）。
- 不给 Agent 开新工具（记忆由 Controller 注入，不给模型「查记忆」的自助工具，避免与 P2-12 的策略变量混淆）。
- 不引入 embedding 作为第一阶段依赖（SQLite + BM25 + metadata 已足够，embedding 只作可选增强）。

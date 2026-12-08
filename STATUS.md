# STATUS

**当前阶段**：W1 Day 5（Benchmark 与轨迹采集）
**当前任务**：W1-08 构建 10 个任务 + Task/Trajectory Schema + 汇总
**最近更新**：2026-12-08

## 各日结论

| Day | 交付 | 证据 |
| --- | --- | --- |
| 1 | 脚手架、统一配置、密钥分离、`doctor` | `pytest tests/test_config.py tests/test_cli.py` |
| 2 | OpenAI 兼容适配器、四工具与参数/边界校验 | `pytest tests/test_model.py tests/test_tools.py` |
| 3 | Agent Loop、四类终止、轨迹落盘、CLI `run` | `pytest tests/test_loop.py` |
| 4 | git 隔离工作区、差异记录、pytest 解析、隐藏测试隔离 | `pytest tests/test_sandbox.py tests/test_verifier.py` |

### Day 3 细节

- `vare/agent/loop.py`：`AgentLoop` 串起 Model → Tool → Observation；`AgentResult` 记录 `stop_reason`（completed / max_steps / wall_clock / token_budget / cost_budget / model_error / error）、步数、工具调用数与无效数、Token、成本、墙钟
- 观察回填：工具任何失败都变 `ERROR:` 文本继续对话；模型异常与未预期异常都被兜住并写进 result，不炸进程
- 轨迹：`logs/<run_id>/trajectory.jsonl`（run_start / assistant / tool / run_end 四类事件）+ `result.json`
- `MockModel` + `--mock script.json` 支持无密钥离线复现

### Day 4 细节

- `vare/runner/sandbox.py`：任务代码复制到 `.vare_workspaces/<run_id>/repo`，`git init` + baseline commit；`diff()` 取 `git diff --cached`（含新建文件）、`changed_files()`、`reset()` 回到基线、`cleanup()` 删除（Windows 只读 git 对象已处理）
- 原始任务目录只读使用：所有改动只发生在副本
- `vare/runner/verifier.py`：`run_public()` 跑工作区可见测试；`run_hidden()` 把隐藏测试复制到工作区外的临时目录，`PYTHONPATH` 指向工作区执行，跑完检查工作区未出现隐藏测试文件
- pytest 输出解析：passed/failed/errors/skipped 计数 + `FAILED`/`ERROR` 用例名；超时与找不到解释器都落到结构化结果

## 测试结果

```
pytest  →  81 passed
```

## 实验产物

- `logs/`：仅测试用的临时目录，仓库内暂无正式轨迹
- 累计付费调用：0，预算消耗 0

## 阻塞问题

- 真实模型基线（Day 6）需要 OpenAI 兼容的 `base_url` + `VARE_API_KEY`；未提供时只能用 `MockModel` 做机制验证，不能产出真实成功率

## 下一步

1. `benchmark/tasks/` 10 个任务（bug 修复 / 函数实现 / 数据处理 / 跨文件修改）+ `manifest.json`
2. Trajectory Schema 与 JSONL 汇总，`evaluation/metrics.py`
3. CLI `run --task` 与 `evaluate --suite` 打通：初始化 → 沙箱运行 → 公开/隐藏验证 → 记录 → 重置

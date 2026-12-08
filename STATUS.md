# STATUS

**当前阶段**：W3 题集扩充完成（38 题，L1–L4 分级），w3 真实模型基线已跑
**最近更新**：2026-12-08

## W3 真实模型基线

`evaluate --suite w3 --tasks task_029..task_038`（Nemotron 3.5 Lightning 30B A3B，免费额度，各 1 次）：**4 成功 / 10 = 0.40**，落在 0.2–0.7 目标区间内。

| 结果 | 任务 |
| --- | --- |
| 通过 | 029 BM25 文献排序、034 按原文分组拆分、035 概率融合、036 IDX 解析契约 |
| 失败（公开+隐藏均未过） | 030 后端状态机 + 断点续跑、031 定位/标签解耦评测、032 RRF 混合检索、033 三条预处理统一、037 训练集隔离 PCA 特征、038 实验运行器账本 |

`task_035` 首轮因 DNS `getaddrinfo failed` 终止（`model_error`，0 Token，基础设施故障），单题重跑通过，已按"基础设施故障与模型能力失败分开统计"归类，不计入模型失败。分级口径下 L3 为 4/8、L4 为 0/2。

数据在 `experiments/20261208-230350-w3/report.json` 与 `logs/task_029-*`…`task_038-*`；`task_035` 重跑轨迹在 `logs/task_035-20261208-230405-18fc/`。

## W3 题集扩充结果

新增 10 题（`task_029`–`task_038`），由 RAG 检索/判定链路、攻击文本预处理、MNIST 非神经网络实验脚本改造而来，去掉数据集与密钥，全部落成 `task.json + repo/ + hidden_tests/ + solution/`，并逐题验证「初始公开测试失败 → 参考解公开+隐藏全通过」。

分级把新旧任务放在同一把尺子上：`level` 字段写入 `benchmark/manifest.json`，L1 = 原 28 题中实测全对的 24 题，L2 = 隐藏测试未过的 `task_015/016/021/025`，L3 = 新增中等题 8 个，L4 = `task_032` RRF 融合与 `task_038` 实验运行器账本。`pytest tests/test_benchmark.py` 同时校验分级数量（24/4/8/2）。

## W2 第 1 步结果

`w2` 套件扩到 **28 个任务**（W1 的 10 个 + 新增 18 个，`task_011`–`task_028`），难度 medium 8 / hard 10，全部通过"初始公开测试失败 → 参考解公开+隐藏全通过"校验。

真实模型实测（Nemotron 3.5 Lightning 30B A3B，18 个新任务各 1 次）：**14 成功 / 4 失败 = 0.778**，失败为 `task_015` 缓存、`task_016` 模板默认值、`task_021` 链路、`task_025` 哈希连接，全部是"公开测试通过、隐藏测试未过"。数据在 `experiments/20261208-205308-w2/`、`20261208-205911-w2/`、`20261208-210711-w2/`。

结论：成功率不再是 1.00，但仍在 0.2–0.7 目标区间之上。继续加任务已接近收益上限（同模型可稳定通过的通用编程题），进一步拉开差距应靠更长链路的任务与步数预算，而不是继续堆题。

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
pytest  →  137 passed（含 38 任务初始失败/参考解通过的自动校验与分级数量校验）
```

## 关键缺陷记录

1. `run_tests` 未指定目标 → pytest 逃逸到宿主 `pyproject.toml` 的 `testpaths`，单步 732s；已修为显式 `--rootdir` + `.` + 清 `PYTEST_ADDOPTS`
2. Windows 只读 git 对象导致工作区清理失败；已修为 chmod 重试
3. `__pycache__` 混入改动记录；已修为沙箱注入 `.gitignore`
4. 模型超时×重试放大延迟；已修为 60s 超时、2 次重试、配置化 `model.max_retries`

## 已知局限与待办

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P0 | 隔离安全性不足 | 现为受限执行环境：git 副本 + 路径白名单 + 受限子进程，无内核级文件系统/网络/系统调用/CPU 内存隔离。Docker Desktop 已装（`C:\Users\SONG SIFAN\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe`），CLI 在 `...\DockerDesktop\resources\bin\docker.exe`，但守护进程未启动，容器后端尚未接入 |
| P1 | 评测重复不足 | W1/W2/W3 均是一任务一次；NIM 出现过单次 143s 延迟与一次 DNS 解析失败，关键对照需重复 3 次并报中位数与波动范围 |
| P1 | 文档不一致 | 已修：PLAN.md 与 STATUS.md 对齐，Day 4 标注为受限执行环境，plan-1.md 已并入 PLAN-W2.md |

- **成功率分层**：L1 旧题仍全对；W2 新题 0.778；W3 新题 0.40（落在 0.2–0.7 目标内）

## 下一步（W2，见 [PLAN-W2.md](PLAN-W2.md)）

1. ~~扩充 Benchmark~~：38 任务就绪（L1 24 / L2 4 / L3 8 / L4 2），w2 实测 0.778，w3 实测 0.40
2. 四组对照：Direct / Retry / Verifier / Verifier + Recovery，同模型同预算
3. Recovery 组件：测试退化检测、git rollback、错误重新诊断
4. 统一评测器 + 每组重复 3 次，报告中位数与波动范围
5. 失败案例库与配对实验报告，基础设施故障与模型能力失败分开统计

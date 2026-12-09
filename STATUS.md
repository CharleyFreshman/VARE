# STATUS

**当前阶段**：四策略对照（direct / retry / verifier / recovery）+ 重复评测落地，w3 55 题基线跑齐，待集群跑矩阵
**最近更新**：2026-12-09

## 四组策略与 Recovery

`vare/runner/strategy.py` 新增策略层，`run_task` / `run_suite` / CLI 全部打通：

| 策略 | 行为 |
| --- | --- |
| `direct` | 单轮 |
| `retry` | 失败重置到 git 基线重跑，最多 `max_rounds` 轮，不给反馈 |
| `verifier` | 每轮跑公开测试，失败摘要回灌同工作区续修 |
| `recovery` | verifier + 最佳快照；公开通过数下降判退化，`git rollback` 回最佳快照并重诊断 |

`Sandbox` 增加 `commit()` / `rollback()`，`TaskOutcome` 记录 `strategy / rounds / rolled_back`。`--repeat N` 让每任务跑 N 次，`report.json` 的 `per_task` 输出中位数与标准差（成功率、墙钟、Token、轮数），`experiments/` 目录名带策略与重复数。

`scripts/run_matrix.py` 一键矩阵：默认只估算，`--execute` 才真正跑。

## w3 全量基线（每任务 1 次，direct）

| 子集 | 结果 | 均值 |
| --- | --- | --- |
| `task_029`–`038`（10 题） | 4/10 = 0.40 | 48.7s |
| `task_039`–`055`（17 题，DSA/Twitter 子集） | 2/17 = 0.118 | 27.0s，13.9k Token |

DSA 子集报告在 `experiments/20261209-002513-w3/report.json`：2 通过（`task_042`、`task_048`），另有 `task_053`、`task_054` 公开通过但隐藏未过，其余 13 题公开即失败。整体成功率 0.167（6/36），落在 0.2–0.7 目标下沿之外，说明 L3/L4 对当前 30B 模型偏难。

### `task_029`–`038` 批次

`evaluate --suite w3 --tasks task_029..task_038`（Nemotron 3.5 Lightning 30B A3B，免费额度，各 1 次）：L3 4/8、L4 0/2。

| 结果 | 任务 |
| --- | --- |
| 通过 | 029 BM25 文献排序、034 按原文分组拆分、035 概率融合、036 IDX 解析契约 |
| 失败（公开+隐藏均未过） | 030 后端状态机 + 断点续跑、031 定位/标签解耦评测、032 RRF 混合检索、033 三条预处理统一、037 训练集隔离 PCA 特征、038 实验运行器账本 |

`task_035` 首轮因 DNS `getaddrinfo failed` 终止（`model_error`，0 Token，基础设施故障），单题重跑通过，按"基础设施故障与模型能力失败分开统计"归类，不计入模型失败。数据在 `experiments/20261208-230350-w3/report.json` 与 `logs/task_029-*`…`task_038-*`；`task_035` 重跑轨迹在 `logs/task_035-20261208-230405-18fc/`。

## W3 题集扩充结果

新增 27 题：`task_029`–`task_038` 由 RAG 检索/判定链路、攻击文本预处理、MNIST 非神经网络实验脚本改造而来，去掉数据集与密钥；`task_039`–`task_050` 由外部 DSA5208 子集合并而来，保留 provenance 与"人工注入缺陷"声明，合并时统一目录结构，并把原本"初始公开测试就通过"的 10 题补到初始必失败、公开/隐藏用例各扩到 3+/5+、描述补全接口约束；`task_051`–`task_055` 由外部 Twitter/CS5224 子集合并而来，自带 mutation 校验。全部落成 `task.json + repo/ + hidden_tests/ + solution/`，逐题验证「初始公开测试失败 → 参考解公开+隐藏全通过」。

分级把新旧任务放在同一把尺子上：`level` 字段写入 `benchmark/manifest.json`，L1 = 原 28 题中实测全对的 24 题，L2 = 隐藏测试未过的 `task_015/016/021/025`，L3 = 新增中等题 15 个，L4 = 新增较难题 12 个。`pytest tests/test_benchmark.py` 同时校验分级数量（24/4/15/12）。

L1 实测恒过、对策略差异零信息，`evaluate` 默认只跑 `--levels L2,L3,L4`（31 题）；L1 中 5 道（`task_001/006/010/023/027`）标记 `smoke`，用 `--smoke` 单独跑，专门验证 harness 本身。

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
| P1 | 评测重复不足 | 已支持 `--repeat N` 与报告中位数/标准差；W1/W2/W3 现存基线仍是一任务一次，正式对照需重复 3 次 |
| P1 | 文档不一致 | 已修：PLAN.md 与 STATUS.md 对齐，Day 4 标注为受限执行环境，plan-1.md 已并入 PLAN-W2.md |

- **成功率分层**：L1 旧题仍全对；W2 新题 0.778；W3 `029`–`038` 为 0.40；W3 `039`–`055` 为 0.118

## 下一步

1. ~~扩充 Benchmark~~：55 任务就绪（L1 24 / L2 4 / L3 15 / L4 12）
2. ~~四组对照与 Recovery 实现~~：`--strategy` 四值 + `Sandbox.commit/rollback` + 退化检测 + 错误重诊断已落地
3. ~~统一评测器 + 重复~~：`--repeat`，`report.json` 带 `per_task` 中位数与波动
4. 集群跑矩阵：`scripts/run_matrix.py --execute`（377 次运行，估算约 7.9h / 14M Token），本地只跑 mock 冒烟
5. 失败案例库与配对实验报告，基础设施故障与模型能力失败分开统计

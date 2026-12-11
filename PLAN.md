# VARE W2 计划 — Verifier / Retry / Rollback / Recovery 配对实验

研究问题：在**相同计算预算**（模型、任务集、Token 上限、墙钟上限）下，Verifier 反馈与 Recovery 能否真正提升 Agent 的任务成功率？

W1 基线 10/10 触顶、无区分度，补难度是前置条件。周计划只保留本文件，做完即删。

## 四组策略

| 策略 | 定义 |
| --- | --- |
| Direct | W1 基线：一次执行到底，无额外反馈循环 |
| Retry | 失败后整体重跑（重置到 git 基线），不区分失败原因 |
| Verifier | 公开测试结果驱动 Retry，失败摘要回灌给模型 |
| Verifier + Recovery | Verifier + 测试退化检测、git rollback 到最佳基线、失败重诊断 |

预算口径：同一模型、同一任务集、同一 `max_steps` / `token_budget` / `wall_clock_s`；多轮策略的额外消耗从总额度里扣，不做总量放宽。**已实现**：`Budget` 跨轮传递剩余步数/Token/墙钟/费用（超支夹到 0 并单独记 `budget_*_overrun`，不抛异常），验证与回滚耗时计入墙钟，报告并列给 ceiling（预算上限）与实际消耗，连续两轮结果相同判无进展提前终止，单任务异常不中断整批（记 `harness_error`）。旧口径（每轮独立满预算）矩阵与新口径 10 题复核均已完成，对比见 STATUS。

## 执行顺序

| 步骤 | 状态 |
| --- | --- |
| 1. 扩充 Benchmark：W2 新增 18 题（实测 0.778），W3 新增 27 题（DSA/Twitter 子集），55 题按实测分级 L1 24 / L2 4 / L3 15 / L4 12 | 已完成 |
| 2. 四组对照实现：`--strategy direct/retry/verifier/recovery`，同模型同预算 | 已完成 |
| 3. Recovery 组件：`Sandbox.commit/rollback`、公开通过数退化检测、失败摘要回灌重诊断 | 已完成 |
| 4. 统一评测器：`--repeat N`，`report.json` 带 `per_task` 中位数与标准差 | 已完成 |
| 5. 集群矩阵：Vanda 377 次运行（L1 冒烟 5 题 ×1 + L2–L4 31 题 × 4 策略 × 3 次），`scripts/run_matrix.py --execute`，估算 ≈7.9h / 14.2M Token | 已完成（372 次 + 冒烟 5 次） |
| 6. 失败库与配对实验报告 | 旧口径 377 次 + 新口径 120 次 + 强模型 120 次全部完成，`REPORT-W2.md` 待写 |

## 分阶段诊断与上限探测（RQ1–RQ3）

| 阶段 | 内容 | 状态 |
| --- | --- | --- |
| A. 失败轨迹诊断 | RAG/NLP/MNIST 6 道失败题（030/031/032/033/037/038）+ DSA5208 4 道（039/041/045/053）逐条分析 | 已完成，归因见 STATUS |
| B. 小规模四策略对照 | 全量矩阵已覆盖；另用**新预算口径**在 10 题（021/030/037/038/039/040/042/045/048/050）× 4 策略 × 3 次复核，验证预算封顶是否改变结论 | 已完成（0.333/0.267/0.400/0.400，verifier 与 recovery 并列） |
| C. 强模型上限探测 | 同 10 题跑 `nvidia/nemotron-3-ultra-550b-a55b`（NIM 免费额度，零成本）：强模型也失败→查题目/工具/测试；强模型成功→证据指向模型能力。不跑全 55 题 | **已完成**（四策略 direct 0.60 / retry 0.733 / verifier 0.700 / recovery 0.733；RQ1 敲定模型主导） |
| D. 完整仓库任务 | 固定 RAG 项目历史版本造 task_056，测文件导航、跨模块理解、测试反馈；成功后扩展 NLP / DSA5208 仓库任务 | 待启动 |
| E. RQ3 上下文成本 | 第 7 周 Context Engineering：Naive/BM25/Agentic/Repository-aware 检索消融 | 按周计划 |

研究问题：RQ1 失败来自模型还是 Agent 系统；RQ2 Verifier/Recovery 提升多少成功率；RQ3 RAG 能否降低上下文成本。

## 已知问题处置

| 级别 | 问题 | 处置 |
| --- | --- | --- |
| P0 | 隔离安全性不足：git 副本 + 路径白名单 + 受限子进程，无内核级隔离 | 可插拔沙箱后端（`local` 现状 / `docker`：只读挂载、禁网、限额）。默认 `local` 跑自有任务，不可信代码强制 `docker`。Docker Desktop 已装未接入 |
| P1 | 评测只跑一轮、NIM 延迟抖动 | `--repeat 3` + 中位数/标准差；集群矩阵按 2 并发提交避免 NIM 免费档 429（模型适配器已加 Retry-After 感知退避） |
| P1 | 集群计算节点缺 git | PBS 脚本 `module load git/2.40.0` |

## 验收标准

- 新增任务全部具备"初始失败 → 参考解通过"自动校验（pytest 全绿）
- 整体成功率显著低于 1.00（已达成：L2 0.25、L3/L4 贴地；0.2–0.7 区间复核结论须在报告如实标注，不得以调低预算粉饰）
- 四组对照同一预算下一键复跑：`python -m vare evaluate --suite w3 --strategy <name> --repeat 3`
- 报告给出三次重复的波动范围（中位数 + 标准差），结论可由 `logs/` + `experiments/` 复算
- 基础设施故障（超时、429、DNS、pytest 逃逸）单独归类，不与模型能力失败混算

## 算力与成本

NIM 免费额度实测（每任务 1 次，direct）：L1 均值 24.5s / 1.2 万 Token，W2 新题约 33s，W3 `029`–`038` 均值 48.7s，W3 `039`–`055` 均值 27.0s / 1.4 万 Token，全量加权约 33s / 2 万 Token。

矩阵 377 次运行，多轮策略按 2.2 倍轮数/验证开销折算 ≈7.9h / 14.2M Token（`python scripts/run_matrix.py` 可复算）。繁重长时任务走集群：Vanda（key 在 `~/rag/.env`、standalone Python 3.12、8 核/作业、credits 余量充足）为主，Atlas serial（1 核免费、单用户 40 作业）做大规模分片备选；本地只做 mock 冒烟与单题抽查。

# STATUS

**当前阶段**：W2 四策略 × 双模型实验全部跑完，报告待写
**最近更新**：2026-12-11
**计划**：[PLAN.md](PLAN.md)（W2，做完即删）　**W1 详细报告**：[report/REPORT-W1.md](report/REPORT-W1.md)

## 能力落地（全部已实现并测试通过）

- **策略层** `vare/runner/strategy.py`：`--strategy direct/retry/verifier/recovery`，同一套 harness、同一预算
  - `retry`：失败重置到 git 基线重跑，最多 `max_rounds` 轮，不给反馈
  - `verifier`：每轮跑公开测试，失败摘要回灌同工作区续修
  - `recovery`：verifier + 最佳快照跟踪；公开通过数下降判退化，`git rollback` 回最佳快照并重诊断
- **沙箱**：`Sandbox.commit()` / `rollback()`（git 快照锚点），diff 以 baseline 为基准
- **重复评测**：`--repeat N`，`report.json` 的 `per_task` 输出中位数与标准差（成功率、墙钟、Token、轮数），实验目录名带策略与重复数
- **集群矩阵**：`scripts/run_matrix.py`（默认只估算，`--execute` 才跑），结果落 `experiments/<时间戳>-matrix/<strategy>/`
- **模型适配器**：429 按 `Retry-After` 感知退避（上限 60s），`max_retries` 提到 5

## 存量基线（Nemotron 3.5 Lightning 30B A3B，NIM 免费额度，$0）

| 数据集 | 口径 | 成功率 | 位置 |
| --- | --- | --- | --- |
| W1 10 题 | 各 1 次 | 10/10 = 1.00（触顶） | `experiments/20261208-195845-w1/` |
| W2 新 18 题 | 各 1 次 | 14/18 = 0.778 | `experiments/20261208-205308/205911/210711-w2/` |
| W3 `029`–`038` | 各 1 次 | 4/10 = 0.40 | `experiments/20261208-230350-w3/` |
| W3 `039`–`055`（DSA/Twitter） | 各 1 次 | 2/17 = 0.118 | `experiments/20261209-002513-w3/` |
| **L2–L4 矩阵（Vanda，旧口径）** | 4 策略 × 3 次 = 372 次 | direct 0.1398 / retry 0.3011 / **verifier 0.3871** / recovery 0.2688 | 见下方「四策略矩阵」 |

分层口径：L1（24 题实测全对）恒过、零信息，`evaluate` 默认跳过；L2 4 题、L3 15 题、L4 12 题为正式对照集。L1 中 5 题标 `smoke` 验 harness 本身（集群冒烟 5/5）。

## 四策略矩阵（Vanda，2026-12-09 完成，旧口径：每轮独立满预算）

31 题 × 4 策略 × 3 次 = 372 次 + L1 冒烟 5 次（direct 5/5）。任务级配对（95% bootstrap CI）：

| 策略 | 成功率 | Δ vs direct | CI | 胜/负题 | Token | 均值墙钟 | 无效调用 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 0.1398 | — | — | — | 1.73M | 164.7s | 5.7% |
| retry | 0.3011 | +0.161 | [+0.075, +0.247] | 14 / 2 | 4.64M | 371.6s | 8.3% |
| **verifier** | **0.3871** | **+0.247** | **[+0.140, +0.366]** | **14 / 0** | 6.45M | 205.8s | **2.8%** |
| recovery | 0.2688 | +0.129 | [+0.011, +0.237] | 11 / 3 | 5.11M | 287.9s | 5.6% |

- **verifier 最优且无退化**（14 涨 0 跌），无效调用率减半，墙钟比 retry 短一半——反馈比盲目重采样高效
- **recovery 反劣于 verifier（−0.118）**：021/039/042/045 被拖坏（0.67–1.00 → 0–0.33），rollback 把当前轮已修好部分丢弃，是设计缺陷，待改 rollback 条件后重跑验证
- Token 效率与收益反向：direct 7.53 成功/M Token vs verifier 5.58
- **口径限制**：旧口径多轮策略各拿 3 份预算，verifier 优势含多预算成分——已由新口径（`Budget` 跨轮扣减）实验补证中

## 新口径复核（30B，10 题 × 4 策略 × 3 次 = 120 次，Vanda，2026-12-10 完成）

题目：021/030/037/038/039/040/042/045/048/050（覆盖 verifier 涨点、recovery 退化点、两模型共同失败点）。预算跨轮共享（`Budget` 扣减），与 direct 等额。

| 策略 | 新口径 | 旧口径（同 10 题） | 变化 |
| --- | --- | --- | --- |
| direct | 0.333 | 0.100 | +0.233（含空回复修复，见下方警告） |
| retry | 0.267 | 0.333 | −0.067 |
| verifier | **0.400** | 0.567 | **−0.167** |
| recovery | **0.400** | 0.200 | +0.200 |

**结论修正**：等预算口径下 verifier 与 recovery **并列最高（0.400）**，并非 verifier 独优；verifier 旧口径的 0.567 里有约 0.17 来自多拿的两轮预算。retry 收益归零（0.333→0.267），证实"重采样红利主要是预算红利"。recovery 从最差回到并列第一，说明旧口径下它被 rollback 拖坏的问题在额度受限后不再主导。

**警告（不可直接对比）**：两批之间代码有变更（空回复误判完成已修），direct 的 +0.233 混入了修复收益与重跑抖动，不能全部归因于口径变化。要严格对比需用同一份代码重跑旧口径。

## 强模型完整结果（550B，同 10 题 × 4 策略 × 3 次 = 120 次，Vanda，2026-12-11）

`nvidia/nemotron-3-ultra-550b-a55b`（NIM 免费额度，工具调用正常）。双模型配对：

| 策略 | 弱 30B（新口径） | 强 550B | Δ（强 − 弱） |
| --- | --- | --- | --- |
| direct | 0.333 | **0.600** | +0.267 |
| retry | 0.267 | **0.733** | +0.466 |
| verifier | 0.400 | 0.700 | +0.300 |
| recovery | 0.400 | 0.733 | +0.333 |

强模型四策略成簇在 0.60–0.73，**策略间差距（≤0.133）远小于跨模型差距（≥0.267）**——**RQ1 敲定：模型能力是任务成功率的主要限制**。

强模型各策略指标：retry 2.49M tok / 115s；verifier 2.09M tok / 177s；recovery 2.45M tok / 181s。retry+recovery 同冠（0.733），verifier 最低（0.700）——反馈策略在强模型上反而不再占优，因为直接修对就够了。

**公平性说明**：强模型每轮耗 19–24 万 Token（弱模型约 5 万），同一 30 万 Token 预算下多轮策略只能跑满 1 轮。预算相同但可用轮数不同，是等算力口径的必然结果。

## 阶段 A：失败轨迹诊断（归档，2026-12-09）

10 道失败题画像：空回复早停 6/10（模型回避型 + harness 误判完成，已修）、测了不修完 2/10（缺验证反馈）、修不闭环 1/10（收敛差）、公开过隐藏挂 1/10（边界未覆盖）。见 `.tmp/diag_traces.py` 与 STATUS 历史版本。

## 集群执行记录

- Vanda：`~/vare/`（standalone Python 3.12 + 仓库 + `cluster.yaml` + `.env` 从 `~/rag/.env` 复制），PBS `vare_matrix.pbs` 按 STRATEGY 变量提 4 个作业，2 并发 + 依赖链防 429
- Atlas：已验证联通（登录节点 Python 3.7、standalone 3.12 可装、计算节点可达 NIM），作大规模分片备选
- 基础设施故障单独归类：首批 4 个并发作业因 429 作废（归档 `experiments/_failed_429/`），修复退避后重提

## 测试结果

```
pytest  →  184 passed（单元测试 + 55 任务初始失败/参考解通过校验 + 分级数量校验）
```

## 关键缺陷记录（均已修复）

1. `run_tests` 未指定目标 → pytest 逃逸到宿主 `testpaths`（单步 732s）；修为显式 `--rootdir` + `.` + 清 `PYTEST_ADDOPTS`
2. Windows 只读 git 对象导致清理失败；修为 chmod 重试
3. `__pycache__` 混入改动记录；修为沙箱注入 `.gitignore`
4. 模型超时×重试放大延迟；修为 60s 超时、配置化 `model.max_retries`
5. 集群计算节点缺 git；PBS 里 `module load git/2.40.0`
6. NIM 429 限流打崩并发作业；修为 Retry-After 感知退避 + 矩阵 2 并发
7. **多轮策略预算不封顶**：每轮 `AgentLoop` 拿满额步数/Token/墙钟，retry/verifier/recovery 总预算 = 单轮 × N，与文档"额外消耗从总额度扣"不一致；修为 `Budget` 跨轮传递剩余预算、验证与回滚耗时入账、无进展提前终止、报告并列 ceiling 与实际消耗（`test_budget_caps_*` / `test_verification_time_counted` / `test_no_progress_early_stop`）
8. **空回复误判完成**：模型返回空 content 且无 tool_calls 时直接 `completed`；修为回灌提示继续、`max_steps` 兜底（阶段 A 诊断发现）
9. **预算超支抛异常中断整批**：共享预算扣减后为负值，撞 `Budget` 的 `ge=0` 校验抛 `ValidationError`，强模型 3 个作业分别在第 10/6/7 次运行处崩掉且 report.json 全丢；修为 `max(0, limit-used)` 夹断 + 超支量单独记录（`budget_tokens_overrun`），并加 `test_budget_overdraft_stops_instead_of_crashing`
10. **单任务异常中断整批**：`run_suite` 未捕获任务级异常；修为捕获后生成 `harness_error` 失败记录继续跑（`test_run_suite_continues_after_task_exception`）
11. **集群计算节点默认 python 无 pytest**：`runner.python` 默认 `python` 解析到 `/usr/bin/python`；修为留空回退 `sys.executable`

## 已知局限

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P0 | 隔离安全性不足 | 受限执行环境（git 副本 + 路径白名单 + 受限子进程），无内核级隔离；Docker 后端待接入 |
| P1 | W1/W2/W3 存量基线均单次 | 正式对照以集群 `--repeat 3` 矩阵为准 |
| P1 | recovery rollback 条件未修 | 旧口径下 rollback 会丢弃当轮已修好部分；新口径与强模型上未再主导 |
| P2 | 强模型只跑了 10 题 | 结论推广到全 55 题需弱/强模型各跑全量（约 1000 次），当前 NIM 免费额度是否撑得住未验证 |

## 下一步

1. 写 `REPORT-W2.md`：旧口径全量矩阵 + 新口径 10 题 + 双模型 10 题完整配对，回答 RQ1（模型主导）/ RQ2（策略收益）
2. recovery rollback 条件修复（只在通过数严格下降时回滚）+ 退化题验证
3. Git 提交推送，清理 `.tmp/`

## 待办（下阶段）

1. 写 `REPORT-W2.md`：旧口径全量 + 新口径 10 题 + 双模型 10 题完整配对
2. recovery rollback 条件修复（只在严格下降时回滚）+ 退化题验证
3. 强模型全 55 题是否值得跑取决于 NIM 免费额度（每轮 20 万 Token × 300 次 ≈ 60M）
4. RQ3 Context Engineering 从第 7 周开始（Naive/BM25/Agentic/Repository-aware 检索消融）
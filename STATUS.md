# STATUS

**当前阶段**：四策略矩阵在 Vanda 集群运行中（377 次），等待 verifier / recovery 结果
**最近更新**：2026-12-09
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

## 实测结果汇总（Nemotron 3.5 Lightning 30B A3B，NIM 免费额度，$0）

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

## 新口径复核 + 强模型上限探测（2026-12-10 提交）

10 题（021/030/037/038/039/040/042/045/048/050，覆盖 verifier 涨点与 recovery 退化点）× 4 策略 × 3 次 = **240 次**，两模型对照：

- 弱：`nvidia/nemotron-3.5-lightning-30b-a3b`（现有）
- 强：`nvidia/nemotron-3-ultra-550b-a55b`（NIM 免费，阶段 C 上限探测，工具调用实测正常）

代码在 `~/vare2/`（含新预算口径），PBS `vare_r2.pbs` 8 个作业依赖链保持 2 并发：弱 1731289–1731292，强 1731293–1731296。估算 240 次 ≈ 4–6h（实测集群单次墙钟为本地 4 倍）。同时修掉两个部署问题：`runner.python` 留空改用 `sys.executable`（跨机器免改配置）、`TimeoutExpired` bytes/str 拼接 TypeError、task_036/037 补 numpy 依赖。

## 阶段A：失败轨迹诊断（RQ1，2026-12-09）

10 道失败题逐条分析（RAG/NLP/MNIST 6 题 + DSA5208 4 题），画像脚本 `.tmp/diag_traces.py`：

| 失败模式 | 题目 | 数量 | 归因 |
| --- | --- | --- | --- |
| **空回复早停**：读完题返回空 content，旧 harness 误判 `completed` | 031/032/037/039/041/045 | 6/10 | 模型能力（回避型）+ harness 缺陷（已修） |
| **测了不修完**：跑 1 次 run_tests 看到失败即结束 | 030/033 | 2/10 | 缺验证反馈循环，verifier 策略的目标场景 |
| **修不闭环**：16 步、4 次无效调用、100k Token，最后测试仍挂 1 例 | 038 | 1/10 | 模型能力（多约束收敛差） |
| **公开全过、隐藏挂**：3 次测试全绿，隐藏规格边界未覆盖 | 053 | 1/10 | 题目边界理解不足 |

**RQ1 初判**：主因是模型（6+1/10 不动手或修不完），harness 侧缺陷 1 个（空回复判完成）已修复——现在空回复会回灌"请给出结论或调用工具"并由 `max_steps` 兜底（`test_loop.py` 2 项新用例）。矩阵在集群按旧口径跑，四策略同口径配对仍公平；verifier 对"测了不修完"与空回复型失败理论上可救，是 RQ2 关键观察点。

## 集群执行记录

- Vanda：`~/vare/`（standalone Python 3.12 + 仓库 + `cluster.yaml` + `.env` 从 `~/rag/.env` 复制），PBS `vare_matrix.pbs` 按 STRATEGY 变量提 4 个作业，2 并发 + 依赖链防 429
- Atlas：已验证联通（登录节点 Python 3.7、standalone 3.12 可装、计算节点可达 NIM），作大规模分片备选
- 基础设施故障单独归类：首批 4 个并发作业因 429 作废（归档 `experiments/_failed_429/`），修复退避后重提

## 测试结果

```
pytest  →  全绿（单元测试 + 55 任务初始失败/参考解通过校验 + 分级数量校验）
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

## 已知局限与待办

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P0 | 隔离安全性不足 | 受限执行环境（git 副本 + 路径白名单 + 受限子进程），无内核级隔离；Docker 后端待接入 |
| P1 | W1/W2/W3 存量基线均单次 | 正式对照以集群 `--repeat 3` 矩阵为准 |
| P1 | 新口径复核 + 强模型探测运行中 | 240 次（8 作业依赖链）跑完后出新旧口径配对报告；recovery rollback 修复待做 |

## 下一步

1. 等待 240 次复核作业完成，取回弱/强双模型 × 4 策略 report.json
2. 配对分析：新旧口径对比（预算封顶是否改变结论）+ 强模型上限（RQ1：强模型也失败 → 查题/工具；强模型成功 → 模型能力）
3. recovery rollback 修复（只在通过数严格下降时回滚），重跑 021/039/042/045 验证
4. `report/REPORT-W2.md` 配对实验报告 + 提交推送
4. 清理 `.tmp/` 与集群侧探针脚本，提交推送

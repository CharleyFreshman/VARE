# REPORT-W4：VARE-CM（阶段性报告）

**范围**：W4 认知记忆路线（`plan.txt`）目前只完成了 Phase 0 协议/校准与 Phase 1 的最小 Memory MVP 垂直切片；本报告记录截至 2026-12-25 的代码、题集校准与首轮留出集配对实验结果。**尚无足够样本给出记忆有效性的主结论**，当前数字只用于确认闭环可跑、题集难度可用与暴露首轮负迁移现象。

**口径**：`nvidia/nemotron-3.5-lightning-30b-a3b`（30B API，免费额度成本记 0，Token 保留）、temperature 0、max_steps 24、单任务 token 预算 300k；其余口径见 [VARE_CM_STATUS.md](../VARE_CM_STATUS.md) 与 `plan.txt`。

## 1. 本阶段完成内容

### 1.1 记忆模块与单元测试（P0 必做）

`tests/memory` 共 34 项测试全绿（Python 本地与 Vanda 全量）：

- `schemas` 状态机与字段校验、`store`（SQLite + 证据 + 快照恢复）、`episodic` 轨迹抽取、`retrieval`（BM25 + 适用性硬过滤）、`controller`（开关、预算截断、过滤参数）、`integration`（注入—执行—写回—快照的端到端闭环）、`tasks`（记忆清单的构建/留出互斥与目录完整性）。

### 1.2 记忆适用性硬过滤（P0 必做，2026-12-25 补齐）

实现位置：[vare/memory/retrieval.py](../vare/memory/retrieval.py) `applicable()`，`rank()` 先过滤再打分；[controller.py](../vare/memory/controller.py) 支持 `agent_role`、`max_age_s`、`clock`；CLI 新增 `--memory-max-age-s`。

硬过滤规则（任一不满足即不进入候选）：

1. 状态：`archived` 一律排除；
2. 任务标签：请求带 `task_family` 时必须与记忆的 `task_family` 严格相等（不再只靠加分，避免跨族盲用），空标签记忆在不带族筛选时才可用；
3. 归属与共享：`owner_agent == agent_role`，或 `visibility == "shared"` 且 `agent_role in allowed_roles`，否则排除（读侧角色隔离）；
4. 时间窗口：设置 `max_age_s` 时按 `updated_at` 计算年龄，超过窗口或时间不可解析即排除；边界 `now - stamp == max_age_s` 保留。

### 1.3 记忆题集：3 道构建题 + 3 道同族留出题（Difficulty 校准）

| 任务 | 划分 | 族 | 30B direct 基线 | 带位 |
| --- | --- | --- | --- | --- |
| mem_01_export_contract | 构建 | 契约（CSV/金额/汇总/转义） | 1/3 = 0.33 | 0.15–0.60 |
| mem_02_dispatch_lease | 构建 | 状态机（幂等/租约/重排） | 1/3 = 0.33 | 0.15–0.60 |
| mem_03_cache_scope | 构建 | 缓存（键隔离/TTL/LRU/失效） | 2/6 = 0.33（同一题面两次 repeat3） | 0.15–0.60 |
| mem_04_ledger_contract | 留出 | 契约 | 1/3 = 0.33 | 0.15–0.60 |
| mem_05_reservation_lock | 留出 | 状态机 | 1/3 = 0.33 | 0.15–0.60 |
| mem_06_config_cache | 留出 | 缓存 | 1/3 = 0.33 | 0.15–0.60 |

- 全部 6 题通过 `check-tasks`（初始失败 / 参考解公开与隐藏全过 / 变异被隐藏测试杀死），题面无缺陷定位注释。
- 校准报告：`experiments/20261225-210353-memory-direct-x3/report.json`（mem_01 终版 1/3）、`experiments/20261225-212527-memory-direct-x3/report.json`（mem_02 终版 1/3）、`experiments/20261225-204148-memory-direct-x3/report.json` 与 `experiments/20261225-210353-memory-direct-x3/report.json`（mem_03 两批合计 2/6）、`experiments/20261225-194129-memory-direct-x3/report.json`（mem_04/05/06 各 1/3）。
- 校准过程说明：旧种子题 9/9=1.00 过易，经加边界/跨文件约束后回调到带内；中间偏难/偏易版本的校准报告保留在 Vanda `~/vare/experiments/`（`20261225-201508` 等），不混入最终值。

### 1.4 留出集记忆配对实验（P0 必做）

新增可复现实验脚本 [scripts/run_memory_paired.py](../scripts/run_memory_paired.py)：

- **构建阶段**：按 manifest 的 `construction` 任务顺序运行（开启记忆，空库起步），每题结束后由 Verifier 结果调用 `memory.observe` 写入候选 Episodic 记忆，结束后保存 `memory_snapshot/`。
- **配对阶段**：对每道留出题（`holdout`）在同一 repeat 内先跑 Memory 臂、再跑 No Memory 臂：
  - No Memory：新空库 + `MemoryController(enabled=False)`，不读不写；
  - Memory：每题都从构建结束时的**同一快照**恢复独立 DB 后再跑（避免留出题之间的顺序污染），可读可写；
  - 同模型、同温度、同预算、同任务顺序；记录成功率、步数、Token、墙钟、注入的 `memory_ids` 与注入 Token 数。
- 汇总指标：配对胜/负/平、成功率差、Token 差、墙钟差、memory hit rate。

首轮（n=3 留出题 × 1 repeat，3 臂共 9 次运行）结果见 §2；这是 pilot 量级，只能作为方向性诊断，不能作为统计显著的记忆收益结论（功效见 `VARE_CM_STATUS.md` §4）。

## 2. 首轮留出集配对结果（pilot，n=3）

数据来自 `experiments/20261225-211937-memory-paired/report.json`（最终题面）：

- 构建阶段：mem_01 成功（16 步）、mem_03 成功（24 步）、mem_02 失败（24 步），分别写入一条 Episodic 记忆。
- 留出阶段：

| 留出题 | Memory 臂 | No Memory 臂 | 配对差 | 记忆命中 |
| --- | --- | --- | --- | --- |
| mem_04_ledger_contract | 失败（8 步，25.0k Token） | 失败（6 步，17.1k Token） | 0（平） | 是，`ep-mem_01…`，70 Token |
| mem_05_reservation_lock | 失败（9 步，30.7k Token） | 失败（24 步，99.1k Token） | 0（平） | 是，`ep-mem_02…`，71 Token |
| mem_06_config_cache | 失败（11 步，32.9k Token） | 成功（17 步，65.3k Token） | −1 | 是，`ep-mem_03…`，68 Token |

- 汇总：Memory 0/3 (0.00)，No Memory 1/3 (0.33)，`success_gain = -0.333`，0 胜 1 负 2 平，memory hit rate 1.00；Memory 臂平均少用 30,985 Token、少 55s（更早停下）。
- 前一版（mem_02 隐藏测试补充前）同一配对的 pilot 结果更差：Memory 0/3 vs No Memory 2/3，`success_gain = -0.667`，0 胜 2 负 1 平，平均少 45.7k Token / 222s（`Vanda ~/vare/experiments/20261225-204223-memory-paired/report.json`，未回传）。两版方向一致：注入成功构建题的经验没有带来增益，反而让模型更早停止。
- 解读（仅假设，未定论）：检索命中了同族经历，但 Raw Episodic 注入后模型更早收手；P0 的适用性硬过滤只能挡住不相关族，挡不住「同族但适用性/质量不足」的经验。下一轮应先做证据晋级与质量过滤（P3-05），再做同规模配对。
- 局限：n=3、记忆仅来自 3 道构建题，不能推广为「记忆无效」；仅方向性诊断。

## 3. 校准收尾记录（2026-12-25 晚）

- mem_02 最终题面（补充 `Queue.jobs(tenant)` 与非法租约参数顺序断言）repeat3 校准 = 1/3（报告 `experiments/20261225-212527-memory-direct-x3/report.json`），落入 0.15–0.60。
- 留出集配对实验最终版见 §2 与 `experiments/20261225-211937-memory-paired/report.json`；Vanda 侧作业 1840901/1840902 均已正常结束。
- 复现命令（Vanda，`~/vare`，`~/vare_py/bin/python3`，NIM key 由 `.env` 提供）：

```bash
python -m vare -c configs/memory.yaml evaluate --suite memory \
  --tasks mem_01_export_contract,mem_02_dispatch_lease,mem_03_cache_scope --repeat 3
python -m vare -c configs/memory.yaml evaluate --suite memory \
  --tasks mem_04_ledger_contract,mem_05_reservation_lock,mem_06_config_cache --repeat 3
python scripts/run_memory_paired.py -c configs/memory.yaml --repeat 1
```

## 3b. 2026-12-27 补记：40 题迁移集、P1 证据机制与三臂脚本

- 题集扩到 5 族 × 8 题 = 40 题（构建/留出各 20，严格互斥，`check-tasks` 全绿，零重复）；单次 30B 基线 11/40 通过（构建 7/20、留出 4/20），报告 `experiments/20261227-122713-memory-direct/`、`20261227-124123-memory-direct/`。注意这是单次筛查，不是 repeat3 最终难度带结论；同日 mem_01 repeat3 出现 3/3 漂移，需复核。
- P1：新增 `vare/memory/applicability.py`、`consolidation.py` 与单测，覆盖 verified 门控、过时/过期、错误记忆反馈降权与恢复、规格冲突裁决；Controller/CLI 接入 `evidence_guided`、`spec_version`。
- 三臂配对脚本 `scripts/run_memory_paired.py` 与离线快照构建/分片合并脚本已就绪（No Memory / Raw Episodic / Evidence-Guided，逐任务胜负、负迁移率、Token/费用差、重复调用率），**尚未完成正式 Vanda 运行**，因此本报告仍只有 §2 的二臂 pilot 结果，不给出三臂结论。

## 4. 未完成事项（对照 plan.txt 末尾清单）

- **P0 适用性硬过滤**：读侧 owner / 角色 / 任务族 / 时间窗口已完成并有单测；写入侧（共享写权限、冲突处理）未做。
- **P0 留出集配对实验**：首轮 pilot 已完成并观察到负迁移；样本量不足（n=3），需扩题到 ≥50 或明确声明只测大效应。
- **P1 多智能体共享**：`owner_agent` / `visibility` / `allowed_roles` 的读侧访问控制与单测已具备（见 `test_retrieval.py`），多 Agent 共享写、冲突与审计未做。
- **P1 记忆使用策略指标**：配对脚本已记录 memory hit rate / 注入 Token，但召回准确度与负迁移案例分类尚未沉淀为指标模块。
- **P2 算法整合**：未开始（仍为自研 BM25，无 embedding / 知识图谱，无跨规模模型对照）。
- **Phase 2 迁移集扩容**：仍只有 6 道（3 构建 + 3 留出），距 ≥50 独立题缺口 44+，需按 taxonomy 继续扩题并逐题校准。

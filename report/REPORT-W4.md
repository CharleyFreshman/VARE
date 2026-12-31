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
- 三臂配对脚本 `scripts/run_memory_paired.py` 与离线快照构建/分片合并脚本已就绪（No Memory / Raw Episodic / Evidence-Guided，逐任务胜负、负迁移率、Token/费用差、重复调用率）；正式运行结果见 §5。

## 4. 未完成事项（对照 plan.txt 末尾清单）

- **P0 适用性硬过滤**：读侧 owner / 角色 / 任务族 / 时间窗口已完成并有单测；写入侧（共享写权限、冲突处理）未做。
- **P0 留出集配对实验**：首轮 pilot 已完成并观察到负迁移；样本量不足（n=3），需扩题到 ≥50 或明确声明只测大效应。
- **P1 多智能体共享**：`owner_agent` / `visibility` / `allowed_roles` 的读侧访问控制与单测已具备（见 `test_retrieval.py`），多 Agent 共享写、冲突与审计未做。
- **P1 记忆使用策略指标**：配对脚本已记录 memory hit rate / 注入 Token，但召回准确度与负迁移案例分类尚未沉淀为指标模块。
- **P2 算法整合**：未开始（仍为自研 BM25，无 embedding / 知识图谱，无跨规模模型对照）。
- **Phase 2 迁移集扩容**：仍只有 6 道（3 构建 + 3 留出），距 ≥50 独立题缺口 44+，需按 taxonomy 继续扩题并逐题校准。

## 5. 三臂配对（n=20）与 Family-Gated Memory 验证（2026-12-28 ~ 2026-12-31）

### 5.1 三臂配对，repeat=1（2026-12-28）

20 留出题 × 1 次 × 3 臂，快照来自 40 题基线报告离线重建，同模型/预算/温度，两分片并行。

- 成功率：No Memory 7/20 (0.350)、Raw Episodic 5/20 (0.250)、Evidence-Guided 7/20 (0.350)。
- 配对：Evidence-Guided vs No Memory gain=0.000（5 胜 5 负 10 平，负迁移 0.25）；Raw Episodic gain=−0.100（4 胜 6 负，负迁移 0.30）。
- 记忆臂平均省 8k（Raw）/13k（Guided）Token，memory hit 20/20。
- 分族：state-machine 0→3（唯一正增益）、contract 2→3；cache 3→0、permissions 1→0（负迁移主源）；numeric 持平。

结论：整体无增益，负迁移集中在 cache/permissions；据此提出「只对 state-machine / contract 放行注入」的 family gate 假设。

### 5.2 Family-Gated Memory 正式验证（2026-12-30/31）

**设计**：20 留出题 × 3 臂 × repeat3 = 180 runs，4 分片各 4h walltime。新增第四臂 `family_gated`：`state-machine`/`contract` 走 Evidence-Guided 注入，`cache`/`permissions`/`numeric` 该臂以空库 + `enabled=False` 运行（等价 No Memory，不读不写），逐行记 `gated_inject`。`numeric` 因构造上与 No Memory 完全等价，同时充当**噪声对照**。temperature=0。报告 `experiments/20261230-gate-merged-report.json`（原始 4 个分片 `20261230-*-memory-paired-gate_S{1..4}/report.json`）。

**总体结果（60 对）**：No Memory 15/60 (0.250)、Evidence-Guided 15/60 (0.250)、Family-Gated 14/60 (0.233)。

| 区块 | n | Family-Gated vs No Memory | Evidence-Guided vs No Memory |
| --- | --- | --- | --- |
| 全部 | 60 | −0.017（7 胜 8 负，neg 0.133，p=1.000） | +0.000（7 胜 7 负，neg 0.117，p=1.000） |
| 门控族（contract+state-machine） | 24 | +0.083（5 胜 3 负，neg 0.125，p=0.727） | −0.042（3 胜 4 负，p=1.000） |
| 对照族（cache+permissions+numeric） | 36 | −0.083（2 胜 5 负，p=0.453） | +0.028（4 胜 3 负，p=1.000） |

分族成功数（12 对/族）：state-machine 0 → gated 3（guided 2）；contract 8 → gated 7（guided 5）；cache 4 → 3（5）；permissions 1 → 0（0）；numeric 2 → 1（3）。

**model_error 重测（2026-12-31）**：首轮 60 对中混入 5 个 `model_error` run（NIM 429 限流 / DNS 故障，两层自动重试全撞死，属基础设施故障而非实验结果），已用 `scripts/retake_model_error.py` 逐臂重跑替换并重生成 4 分片报告与合并报告；`task_035`（12-08 老 w3 报告）同样本地同口径重跑替换（10 题成功率仍 0.300）。重测使 No Memory 14→15、对照族 Family-Gated 修正为 −0.083，**失败判定不变**；旧 run 目录保留审计。

**判定：未通过核心验收（失败）**。Family-Gated 在留出集上整体 gain=−0.017、负迁移 13.3%，门控族 +0.083 落在对照族 −0.083 所示的噪声带内（p=0.727），不可重复。中途在 S1+S2 子集（10 题 21 对）曾出现门控族 +0.238（5 胜 0 负，p=0.062）的正向苗头，补满 24 对后回落到 +0.083 —— 这是小样本不一致对被放大的典型假信号，可作为「先看满样本再下结论」的实例。

**可保留的唯一稳定信号**：state-machine 族在两次独立实验（n=20 单次、n=20×3）中都是记忆臂唯一稳定正增益（0→3 与 0/12→3/12），但绝对值太小（3/12），不足以支撑机制结论。contract 族在 repeat3 下反而从 8/12 降到 7/12（guided 5/12），说明「contract 可迁移」不成立。

**噪声对照的价值**：`numeric` 族 Family-Gated 与 No Memory 构造等价，60 对聚合后完全相等（1/12 vs 1/12），证明比较链路本身无系统偏置；但单次子集上仍出现过 1/9 的偏离，说明 n≈10 量级的差异必须视为噪声。

**成本**：记忆臂平均省 ~5k（gated）/~7k（guided）Token/题，无增益前提下属纯成本节约，不构成效用收益。

**按 plan.txt 末尾指令**：本轮结论为「失败 → 冻结 VARE-CM，保留工程成果与负向研究结论；不开发 CML 多 Agent、不增加复杂记忆层」。失败归因优先级（按计划）：任务族定义过于粗糙（族内难度与错误机制异质，state-machine 之外无共同可迁移结构）> 记忆质量（verified Semantic 为任务级经验摘要，跨题可复用信息有限）> 模型能力（30B direct 基线在多族仅 0–1/12，缺乏可利用空间）。

# VARE-CM 状态（W4）

**当前阶段**：W4 已收口。Family-Gated Memory 验证未通过（20 题 × 3 重 = 60 对，整体 gain=−0.017、负迁移 0.133，见 §1f；6 个 `model_error` 故障运行已于 2026-12-31 全部重测，判定不变），按 plan.txt 末尾指令冻结 VARE-CM，保留工程成果与负向结论，不进入 CML。
**最近更新**：2026-12-31
**口径**：本文件只记 W4 的阶段状态、协议与待办；研究结论写 `report/REPORT-W4.md`，W1–W3 的结论见 `report/REPORT-W1..W3.md`。计划正文见 [plan.txt](plan.txt)。

## 1. Phase 0 任务状态

| ID | 任务 | 状态 | 产物 / 说明 |
| --- | --- | --- | --- |
| P0-01 | 检查 main、STATUS、README、报告与测试 | 已完成 | 全量测试在 Vanda 作业 1820621 rc=0（279 项 / 1 skip / 2m25s） |
| P0-02 | 建 v1.0 tag 与 `vare-cm` 开发分支 | 已完成 | tag `v1.0` 打在 W3 交付提交上；开发分支 `vare-cm` |
| P0-03 | REUSE_MAP | 已完成 | [REUSE_MAP.md](REUSE_MAP.md) |
| P0-04 | trajectory/result/report 完整性 | 部分完成 | `logs/` 与 `experiments/` 已被 W3 复算验证；W4 需要的是「序列级」字段，待 Phase 1 定 schema 后补 |
| P0-05 | Memory Schema、事件格式、版本机制 | 已完成 | [vare/memory/schemas.py](vare/memory/schemas.py) + [tests/memory/test_memory_schema.py](tests/memory/test_memory_schema.py)（10 项全绿） |
| P0-06 | 冻结模型/预算/指标/种子 + 功效估算 | 部分完成 | 模型与预算口径见 §3/§4；API 快照版本需在首次调用时钉死 |
| P0-07 | 任务族 taxonomy 与数据划分 | 草案完成 | [benchmark/memory/TAXONOMY.md](benchmark/memory/TAXONOMY.md)（族定义 + 三级迁移距离 + 现有题映射；题量缺口 35+） |
| P0-08 | 任务序列、污染检查、隐藏测试隔离规则 | 待办 | 规则已在 plan.txt 约束 8/9/16 与 taxonomy §4 写明，需落成执行器 |
| P0-09 | 本文件 + 实验配置 + 预算公式 | 已完成 | 本文档 §3/§4 |
| P0-10 | 逐题 30B 基线校准（难度带 0.15–0.60） | 已完成（历史题） | [BASELINE_30B.md](benchmark/memory/BASELINE_30B.md)：56 题全部有 30B direct 基线（新增 19 题补跑 18/19 成功）。**可测带只有 8 题**，过易 20 题，全失败 25 题 → 现有题集双峰，不能做迁移测试集 |
| 新题种子 + 留出题 | Phase 2 前置：6 道多文件题（3 构建 + 3 留出，同族配对） | 已完成并全部入带 | `benchmark/memory/tasks/mem_01..03`（构建）与 `mem_04..06`（同族留出），均过 `check-tasks`（初始失败 / 参考解 public+hidden 全过 / 变异被杀死）。最终冻结题面 30B direct（`configs/memory.yaml`，temperature 0，max_steps 24）校准：mem_01 1/3、mem_02 1/3、mem_03 2/6（两批 repeat3 合计）、mem_04/05/06 各 1/3，全部落在 0.15–0.60；报告 `experiments/20261225-210353`、`20261225-212527`、`20261225-204148`、`20261225-194129`（均 `-memory-direct-x3/report.json`）。明细见 [BASELINE_30B.md](benchmark/memory/BASELINE_30B.md) 末节。首轮配对实验：`experiments/20261225-211937-memory-paired/report.json`（见 §1c） |

## 1b. Phase 1 任务状态（Memory MVP 垂直切片）

| ID | 任务 | 状态 | 产物 |
| --- | --- | --- | --- |
| P1-01 | SQLite Memory Store + JSON 证据存储 | 已完成 | [store.py](vare/memory/store.py)（含快照/恢复）+ [test_store.py](tests/memory/test_store.py) |
| P1-02 | Episodic Memory 从轨迹抽取 | 已完成 | [episodic.py](vare/memory/episodic.py) + [test_episodic.py](tests/memory/test_episodic.py) |
| P1-03 | BM25 + Metadata 候选检索 | 已完成 | [retrieval.py](vare/memory/retrieval.py)（零依赖 BM25；P0 补齐 `applicable` 硬过滤：状态/任务标签/owner 或 shared 角色/时间窗口，先过滤再打分）+ [test_retrieval.py](tests/memory/test_retrieval.py)（12 项，含过滤用例） |
| P1-04 | Memory Controller 与 No Memory 开关 | 已完成 | [controller.py](vare/memory/controller.py)：`enabled=False` 不读不写，block 为空 |
| P1-05 | 候选记忆注入 Agent Loop | 已完成 | [loop.py](vare/agent/loop.py) 新增 `memory_block`（空串时行为不变，`run_start` 记 `memory_chars`）；[strategy.py](vare/runner/strategy.py) 检索并记录 `memory_ids` / `memory_tokens` |
| P1-06 | 记录检索/注入/使用/结果 | 已完成 | 轨迹 `run_start.memory_chars`、`StrategyResult.memory_ids/memory_tokens`、记忆 `evidence_refs` |
| P1-07 | 记忆 Token/时间/费用入账 | 已完成 | `MemoryUsage.injected_tokens` 受 `max_tokens` 硬约束；真实 Token 以模型 usage 计（注入内容本身计入 prompt）；免费额度下成本记 0 |
| P1-08 | 执行结束后由 Verifier 生成候选记忆 | 已完成 | [harness.py](vare/runner/harness.py) `run_task` 在 public/hidden 判定后调用 `memory.observe`，产出 `candidate` 级 Episodic 记录 + evidence JSON |
| P1-09 | 快照、恢复、任务间持久化 | 已完成 | `MemoryStore.snapshot/restore`、SQLite 落盘跨进程持久化，见 `test_snapshot_and_restore` |
| P1-10 | 端到端集成测试 | 已完成 | [test_integration.py](tests/memory/test_integration.py)：No Memory 复现原行为 / 执行后写入 / 历史经验注入 + 新经历更新 + 快照恢复；真实序列冒烟 `experiments/20261224-195854-memory-direct`；留出集配对实验见 §1c |
| CLI | `--memory-db` / `--no-memory` / `--memory-top-k` / `--memory-max-age-s` | 已完成 | [cli.py](vare/cli.py)；冒烟真实序列见实验记录 |

## 1c. P0 适用性硬过滤与留出集配对实验（2026-12-25）

- **适用性硬过滤**：`retrieval.applicable` 先过滤再打分；规则 = 排除 archived、`task_family` 严格相等（请求带族时）、`owner_agent == agent_role` 或 `shared` 且角色在 `allowed_roles`、`updated_at` 在 `max_age_s` 窗口内（时间不可解析视为过期）；`MemoryController` 支持 `agent_role`/`max_age_s`/`clock`，CLI 暴露 `--memory-max-age-s`；单测覆盖任务族/角色权限/时间边界/controller 透传。
- **留出集配对实验**：新增 [scripts/run_memory_paired.py](scripts/run_memory_paired.py)：构建集按序写入记忆→快照；留出集每题从同一快照恢复 Memory 臂，配对 No Memory 臂（空库+关开关），同模型/预算/温度。
- **结果（pilot，n=3 留出题 × 1 repeat）**：Memory 0/3 vs No Memory 1/3，`success_gain=-0.333`（0 胜 1 负 2 平），memory hit rate 1.00，Memory 臂平均少 30,985 Token / 55s；mem_06 基线可解而 Memory 臂 11 步早停失败，mem_04/05 双败。前一版 pilot 为 Memory 0/3 vs No Memory 2/3（`gain=-0.667`，平均少 45.7k Token），方向一致：Raw Episodic 注入出现负迁移/无增益。报告 `experiments/20261225-211937-memory-paired/report.json`；样本仅 3 题，属方向性诊断，下一步按 P3-05 做证据晋级/质量过滤后再配对。

## 1e. 三臂配对正式实验（2026-12-28 跑完，2026-12-30 收尾）

- **口径**：20 留出题 × 1 repeat × 3 臂（`no_memory` / `raw_episodic` / `evidence_guided`），构建集快照复用 `experiments/20261227-snapshots-from-baseline`（由 40 题基线报告离线重建，两臂各 20 条 verified Semantic），模型/预算/温度固定，臂序按题轮换。分片 A（state-machine+contract 前 10 题）与 B（cache/permissions/numeric 后 10 题）并行，各 4h walltime 内跑完。
- **结果（合并报告 `experiments/20261228-paired4-merged-report.json`，原始 `20261228-174925-memory-paired-paired4{A,B}/report.json`）**：
  - 成功率：`no_memory` 7/20 (0.350)、`raw_episodic` 5/20 (0.250)、`evidence_guided` 7/20 (0.350)。
  - 配对胜负：`evidence_guided` vs `no_memory` gain=0.000（5 胜 5 负 10 平，负迁移 0.25）；`raw_episodic` gain=-0.100（4 胜 6 负，负迁移 0.30）。
  - Token：记忆臂平均省 ~8k（raw）/ ~13k（guided），memory hit 20/20。
  - 分族：`state-machine` 记忆臂 0→3（唯一正增益族）、`contract` 2→3（guided）；`cache` 3→0、`permissions` 1→0（记忆注入清零，负迁移主源）；`numeric` 持平。
- **结论**：与 pilot 方向一致——当前注入对 cache/permissions 族造成负迁移，整体无增益；省 Token 是稳定收益。按族分层过滤（family gate 只放行 state-machine/contract 类）是下一步 P2 整合的首选改动。
- **过程修复（2026-12-28）**：① `loop.py` 记忆 block 由 goal 前移到 goal 后（此前记忆指令压在任务描述之前导致 11 步早停）；② `harness.py` 新增 `model_error_retries`（NIM API 间歇故障自动重跑，默认 2，`--model-error-retries`），`run_memory_paired.py` 同步支持并加 `--resume-dir` 断点续跑；定向测试 96 项通过。
- **未完成**：40 题 repeat3 校准（两次 4h 截断，半程 26/40 作废）；分族负迁移的根因定位。

## 1f. Family-Gated Memory 验证实验（2026-12-30 启动，进行中）

- **目的**：验证 PLAN §L335-346 的 Family-Aware Selective Memory —— 只对 `state-machine` / `contract` 族注入记忆，`cache` / `permissions` 默认不注入，`numeric` 作对照；比较 `no_memory` / `evidence_guided` / `family_gated`。
- **实现**：`scripts/run_memory_paired.py` 新增第四臂 `family_gated`（`GATE_FAMILIES = ("state-machine","contract")`，`--gate-families` 可改）。放行族走 evidence_guided 注入，其余族该臂直接以空库 + `enabled=False` 运行（等价 no_memory，不读不写），逐行记 `gated_inject` 便于审计。快照复用 `20261227-snapshots-from-baseline`，同模型/预算/温度，臂序按 repeat 轮换。
- **设计**：20 留出题 × 3 臂 × repeat3 = 180 runs，4 分片（S1 contract×3+numeric×2 / S2 state-machine×4+numeric×1 / S3 contract×1+numeric×2+cache×2 / S4 cache×1+permissions×4），每片 4h walltime。smoke 先行验证门控（contract 题 hit=1、cache 题 hit=0）通过后才提交正式作业。
- **最终结果（4 分片全部完成并合并，20 题 × 3 重 = 60 对，报告 `experiments/20261230-gate-merged-report.json`；2026-12-31 重测 5 个 `model_error` 运行后定稿）**：
  - 总体：`no_memory` 15/60 (0.250)、`evidence_guided` 15/60 (0.250)、`family_gated` 14/60 (0.233)；family_gated vs no_memory gain=−0.017（7 胜 8 负，p=1.000），evidence_guided gain=0.000（7 胜 7 负）。
  - 门控族（contract+state-machine，24 对）：family_gated +0.083（5 胜 3 负，p=0.727），evidence_guided −0.042。
  - 对照族（cache+permissions+numeric，36 对）：family_gated −0.083（2 胜 5 负，p=0.453），evidence_guided +0.028。
  - 分族成功数（每族 12 对）：state-machine 0 → gated 3（guided 2）；contract 8 → gated 7（guided 5）；cache 4 → 3（5）；permissions 1 → 0（0）；numeric 2 → 1（3）。
  - **判定：未通过验收（失败）**。中途 S1+S2 子集曾出现门控族 +0.238（5 胜 0 负，p=0.062）的苗头，补满 24 对后回落至 +0.083，属小样本假信号。
- **model_error 重测（2026-12-31）**：60 对中混入 5 个 `model_error` run（NIM 429/DNS 故障，两层重试全撞死，非实验失败），按口径全部重测——`scripts/retake_model_error.py` 逐臂重跑并替换 pairs.jsonl，4 分片 report 重生成、合并报告重算；另 `task_035`（12-08 老 w3 报告）本地同口径重跑替换 outcome（10 题成功率仍 0.300）。重测后 `no_memory` 14→15、`family_gated` 统计修正，**失败判定不变**。旧 run 目录保留审计。
- **噪声对照**：`numeric` 族在 `family_gated` 下与 no_memory 构造等价，60 对聚合后完全相等（1/12 vs 1/12），证明比较链路无系统偏置；但子集上出现过 1/9 偏离，说明 n≈10 的差异必须按噪声处理。
- **按 plan.txt 末尾指令处置**：本轮判定失败 → 冻结 VARE-CM，保留工程成果与负向结论，不开发 CML、不加复杂记忆层。唯一稳定信号是 state-machine 族两次独立实验均为记忆唯一正增益族（0→3、0/12→3/12），但绝对值过小（3/12）不足以支撑机制结论。失败归因：族定义过粗（除 state-machine 外族内异质，无可迁移共同结构）> 记忆质量（任务级摘要跨题复用信息有限）> 模型能力（多族 30B 基线仅 0–1/12，无利用空间）。

## 1g. 可视化（2026-12-31）

- `visualization/build.py` 生成离线静态页：`out/index.html`（策略矩阵、记忆配对、实验清单、30 条本地运行）、`out/w4.html`（Wilson 95% CI、反事实网格、正/负迁移明细、分族收益、早停检查）、`out/replay/<run_id>.html`（逐步回放工具调用与 edit_file 红绿 diff）。纯标准库、无 CDN。
- `experiments/20261230-gate-merged-report.json` 重建为含 60 对逐对明细 + CI + 正负迁移清单的唯一数据源；`by_family` 与三区块（all/gated/control）均给出 CI 与 McNemar p。
- `visualization/fetch_traces.py` 从集群把 W4 逐次运行轨迹取回 `logs/`，取回后 w4 页迁移表的「回放」列自动可用。**当前本机 DNS 解析不了 `vanda.nus.edu.sg`，W4 轨迹尚未取回**，故迁移表回放列暂为 `—`。

## 2. 下一批可执行项（按依赖排序）

1. P0 收口（已完成）：标签/分支已建；`tests/memory` 34 项全绿；适用性硬过滤（任务族/owner 或 shared 角色/时间窗口）已实现并有单测；6 道种子+留出题全部校准到 0.15–0.60；留出集 No Memory vs Memory pilot 已跑出负迁移信号（§1c）。
2. 40 题 repeat=3 难度校准与题面微调：单次筛查只作初筛；需用完残留 40 题 repeat3 确认带位，并处理共享写权限、召回指标准确度、P2 算法整合等清单剩余项。
3. 三臂正式实验：**已完成**（§1e，n=20 无增益、按族有正信号）。
4. Family-Gated Memory 验证：**已完成并判定失败**（§1f），W4 收口，不再扩展记忆机制。

## 3. 固定总预算公式

单任务成本（Token）：

```
C_task = C_ctx_read + C_memory_retrieve + C_memory_inject + C_infer + C_verify
```

- `C_ctx_read`：Agent 读文件/搜索的工具输出 Token
- `C_memory_retrieve`：检索本身的开销（BM25 为 0；agentic/embedding 检索按实际调用计）
- `C_memory_inject`：注入上下文的记忆 Token × 步数（每步都在上下文里，按实际累计）
- `C_infer`：模型 prompt + completion
- `C_verify`：跑测试与重放验证的开销（重放验证按次数均摊记入被晋级的那条记忆）

净效用（用于 G0–G5 对照）：

```
NetUtility = ΔSuccess × TaskValue − ΔToken × Price
```

`TaskValue = 1` 表示只看成功率；`Price` 用当前 API 单价，免费额度下记 0 但保留 Token 列以便日后换算。

## 4. 统计功效（P0-06 估算，正态近似、双侧 α=0.05、power=0.8）

配对设计下 `n_所需 ≈ 7.85 × σ² / δ²`，σ 为任务级配对差的方差，δ 为要检出的成功率差。

| 可检出 δ | σ=1（最坏，二值差） | σ=0.55（约 30% 不一致对，较现实） |
| --- | --- | --- |
| 0.10 | ~784 | ~237 |
| 0.15 | ~348 | ~105 |
| 0.20 | ~196 | ~59 |
| 0.25 | ~125 | ~38 |

结论：若只想要「记忆有效」的方向性结论，δ=0.20 / n≈60 是可接受下界；若要对标 W3 那种噪声底（同配置两次运行差 0.08），必须 δ≤0.10 或 n≥240。**因此迁移测试集 ≥50 只是下限，不是充分值**——Phase 2 冻结前必须写出本实验实际可检出的 δ。

> P0-10 的实测结果把这条约束坐实了：现有题里只有 8 题落在可测带，缺口 40+，且 23 题是 30B 全失败（对记忆研究是「无信号」题）。Phase 2 的题量必须新建，不能靠现有 56 题扩。

## 1d. 2026-12-27 进展：40 题迁移集与 P1 证据机制

- **题集扩容**：`benchmark/memory/manifest.json` 升至 `memory_transfer_v2`：contract / state-machine / cache / permissions / numeric 5 族各 8 题（4 构建 + 4 留出），共 40 题；`scripts/build_memory_suite.py` 可重建，`check-tasks` 全绿，代码查重 0 对。逐题单次 30B 基线 11/40 通过（构建 7/20、留出 4/20），报告见 `experiments/20261227-122713-memory-direct/` 与 `20261227-124123-memory-direct/`；repeat=3 最终难度带校准未完成。
- **P1 机制**：新增 `vare/memory/applicability.py`（作用域词项/版本/过期/证据门控与冲突对检测）、`vare/memory/consolidation.py`（同族成功经历合并为 verified Semantic；失败/争议降权、过期 deprecated、冲突裁决）；`MemoryController` 支持 `evidence_guided`/`spec_version` 与结果反馈 `on_outcome`；CLI 增 `--memory-evidence-guided/--memory-spec-version`。
- **三臂评测**：`scripts/run_memory_paired.py` 支持 `no_memory/raw_episodic/evidence_guided` 三臂、固定模型/预算、逐任务结果、负迁移率、Token/费用差、重复工具调用率；`scripts/build_snapshot_from_report.py` 可离线从 direct 轨迹重建构建集快照，`scripts/merge_memory_paired.py` 合并分片报告。**尚未在 Vanda 跑完三臂正式实验**。
- **单测**：`tests/memory` 新增 `test_applicability.py`、`test_consolidation.py`、`test_paired_metrics.py`，全部通过。

## 5. 仓库状态（2026-12-30）

- 本轮新增/改动：`vare/agent/loop.py`（记忆 block 移到 goal 之后）、`vare/runner/harness.py`（`model_error_retries`）、`vare/cli.py`（`--model-error-retries`）、`scripts/run_memory_paired.py`（重试 + `--resume-dir` + pairs.jsonl 落盘）；README W4 行同步三臂结果。
- 实验产物：Vanda `~/vare/experiments/20261228-174925-memory-paired-paired4{A,B}/`；本地 `experiments/20261228-paired4-merged-report.json`。Vanda 侧临时脚本（inspect/tally/probe/early_stop、paired4/cal4 PBS）已删除，无排队作业。
- 未提交原因：按计划待研究者审核后统一提交到 `vare-cm` 分支（不推送）。

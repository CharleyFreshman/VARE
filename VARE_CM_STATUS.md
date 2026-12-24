# VARE-CM 状态（W4）

**当前阶段**：Phase 1 垂直切片已实现（P1-01..P1-09 代码 + 28 项单测通过；P1-10 真实序列冒烟进行中）；P0-02 已完成（tag `v1.0` → 分支 `vare-cm`）
**最近更新**：2026-12-24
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
| 新题种子 | Phase 2 前置：3 道多文件样板题 | 已完成（repeat 3：偏易，需加难度） | `benchmark/memory/tasks/mem_01..03`（契约 / 状态机 / 缓存三族，各 2 个源文件），`check-tasks` 3/3 `ok=True`（mem_02 变异杀死 2/2）。Vanda 30B direct `--repeat 3`（作业 1828982）：9/9 全过，mem_01/02/03 各 3/3，均值 12.4 步、34.3k 中位 Token、71.6s → 成功率 1.00，高于 0.15–0.60 可测带上限，需加难度后重测；报告 `experiments/20261224-220840-memory-direct-x3-L3/report.json`。注：首次作业 0/9 是 `configs/memory.yaml` 的 `runner.python: python` 在 Vanda 指向无 pytest 的 `/usr/bin/python`，已删除该项（回退 `sys.executable`）。配置 `configs/memory.yaml` |

## 1b. Phase 1 任务状态（Memory MVP 垂直切片）

| ID | 任务 | 状态 | 产物 |
| --- | --- | --- | --- |
| P1-01 | SQLite Memory Store + JSON 证据存储 | 已完成 | [store.py](vare/memory/store.py)（含快照/恢复）+ [test_store.py](tests/memory/test_store.py) |
| P1-02 | Episodic Memory 从轨迹抽取 | 已完成 | [episodic.py](vare/memory/episodic.py) + [test_episodic.py](tests/memory/test_episodic.py) |
| P1-03 | BM25 + Metadata 候选检索 | 已完成 | [retrieval.py](vare/memory/retrieval.py)（零依赖 BM25、task_family 加成、已归档过滤）+ [test_retrieval.py](tests/memory/test_retrieval.py) |
| P1-04 | Memory Controller 与 No Memory 开关 | 已完成 | [controller.py](vare/memory/controller.py)：`enabled=False` 不读不写，block 为空 |
| P1-05 | 候选记忆注入 Agent Loop | 已完成 | [loop.py](vare/agent/loop.py) 新增 `memory_block`（空串时行为不变，`run_start` 记 `memory_chars`）；[strategy.py](vare/runner/strategy.py) 检索并记录 `memory_ids` / `memory_tokens` |
| P1-06 | 记录检索/注入/使用/结果 | 已完成 | 轨迹 `run_start.memory_chars`、`StrategyResult.memory_ids/memory_tokens`、记忆 `evidence_refs` |
| P1-07 | 记忆 Token/时间/费用入账 | 已完成 | `MemoryUsage.injected_tokens` 受 `max_tokens` 硬约束；真实 Token 以模型 usage 计（注入内容本身计入 prompt）；免费额度下成本记 0 |
| P1-08 | 执行结束后由 Verifier 生成候选记忆 | 已完成 | [harness.py](vare/runner/harness.py) `run_task` 在 public/hidden 判定后调用 `memory.observe`，产出 `candidate` 级 Episodic 记录 + evidence JSON |
| P1-09 | 快照、恢复、任务间持久化 | 已完成 | `MemoryStore.snapshot/restore`、SQLite 落盘跨进程持久化，见 `test_snapshot_and_restore` |
| P1-10 | 端到端集成测试 | 已完成 | [test_integration.py](tests/memory/test_integration.py)：No Memory 复现原行为 / 执行后写入 / 历史经验注入 + 新经历更新 + 快照恢复；真实序列冒烟 `experiments/20261224-195854-memory-direct`：mem_01 成功→写入 `ep-mem_01…`（`memory_chars=0`）；mem_02 注入 275 字符历史经验后 public 过 / hidden 挂→写入失败经历（`hidden_ok=False`） |
| CLI | `--memory-db` / `--no-memory` / `--memory-top-k` | 已完成 | [cli.py](vare/cli.py)；冒烟真实序列见实验记录 |

## 2. 下一批可执行项（按依赖排序）

1. P0-02：确认后打 tag、开 `vare-cm` 分支（纯本地、1 分钟）。
2. 种子题带位固化：`configs/memory.yaml` 三题 `--repeat 3` 已完成，实测 1.00 偏易 → 给 mem_01..03 加难度或重造，直到落在 0.15–0.60。
3. Phase 1 垂直切片：SQLite Store + Episodic 抽取 + BM25 + Controller（No Memory 开关）+ 三臂评测。
4. 按种子模板扩题到 40+（族覆盖见 TAXONOMY §3），逐题跑基线入带后才冻结迁移集。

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

## 5. 仓库状态（2026-12-24）

- 已改动未提交：`PLAN.txt`、`STATUS.md`、`plan.txt`（W4 口径与整理）、新增 `vare/memory/`、`tests/memory/`、`REUSE_MAP.md`、`VARE_CM_STATUS.md`、`benchmark/memory/`（TAXONOMY + 3 道种子题 + BASELINE_30B）、`configs/memory.yaml`，以及两次 30B 校准实验与 logs。
- 未提交原因：等 P0-02 一起打 tag 与切分支，避免主线上出现半成品提交。

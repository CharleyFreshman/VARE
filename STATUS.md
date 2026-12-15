# STATUS

**当前阶段**：交付收口 — 0/20/40 步消融与留出集均完成（GRPO 训练题 +0.036、留出集 −0.043、40 步 0.686，增益不可迁移且非步数不足）；CS5224 pilot 10 题已补可见失败测试并通过 `check-tasks`；Adapter 归档清单与 README 复现自检完成
**最近更新**：2026-12-14
**定位**：只记当前进展与下一步。任务清单与验收见 [PLAN.md](PLAN.md)，用法与口径见 [README.md](README.md)，历史结论见周报。
**报告**：[W1](report/REPORT-W1.md)｜[W2](report/REPORT-W2.md)｜[W3–W5](report/REPORT-W3.md)

## 最近完成

- P0-1 ~ P0-4：Recovery 回滚条件（退化题回归 4/4）、Docker 执行后端、task_056 真实仓库任务、轨迹数据管线（W3 附录 A）
- P1 SFT / DPO / 拒绝采样 RFT 三条路线负向定稿；7B 基座不解决问题（easy 题 1.5%）（W3 §2–4）
- P2-10 生成 Benchmark 收满 30 题，`check-tasks` 30/30 `ok=True`、重复对 0（W3 §6）
- 14 题极简单步校准集、`vare step-eval`、GRPO 奖励逐条落盘（`reward_rows.jsonl`）已就位（W3 §5）
- 留出集 `benchmark/generated/step_holdout`（14 题，函数名与模板族同训练集无交集），`python scripts/make_step_set.py --set holdout` 自检 14/14（残缺 0.05 / 参考解 1.0）
- 恒错题归因（W3 §5.5）：6 道 10 次全错的题全部是「输出自洽但缺验收契约」，`code_rate` 恒 1.0，不是代码生成能力问题
- 真实仓库 pilot 接入（W3 §6.1）：修好 verifier 的 `repo/src` 路径与 `validate_task` 的 solution 子目录复制；10 题各补一条可见失败断言，`check-tasks` **10/10 `ok=True`**
- Adapter 归档清单 [adapters/MANIFEST.md](adapters/MANIFEST.md)：8 个 adapter 的基座/超参/种子/数据/复现命令；2 个 GRPO adapter 本地归档（含 `reward_rows.jsonl`），SFT/DPO 在集群
- README 复现自检：`vare` 的 11 个子命令、`step-eval` 参数、README 引用的 8 个脚本/配置全部实测存在；全量测试通过（216 项，1 skip）

## 最新实验（2026-12-13 ~ 14）

| 实验 | 结果 | 位置 |
| --- | --- | --- |
| L1 校准（24 题 × 6 组） | base 4/4/4/3 题（0.125–0.167），SFT 0/24 ×2，DPO 1/24；单次抖动 ≈0.04，后训练差距不重叠 | W3 §2–3 |
| on-policy 采样 | 30 题 ×6 5/180；11 道 easy 题 3B 0/66、4/66、2/66，7B 1/66 | W3 §4 |
| 单步校准集（1752093） | base 与 GRPO adapter 逐条同分：pass 0/28、奖励恒 0.05（160/160）、`frac_reward_zero_std=1` | W3 §5 |
| 奖励缺陷定位 | `score_code` 硬编码 `python`，节点 `/usr/bin/python` 无 pytest，测试从未执行；改 `sys.executable` 后集群实测正确实现 1.0、缺陷代码 0.05 | W3 §5.1 |
| 单步校准集（1753468/1753479，修复后） | 3B base **pass@1 = 9/14 = 0.643**（单次）、**21/28 = 0.75**（重复 2 次），mean_score 0.66/0.76；未过题 0.05 且 `rc=1`（测试真实执行） | W3 §5.2 |
| 训练 venv 缺 pytest | `ensure_pytest()` 在 GRPO 前直接报错（不再静默常数奖励），补装 pytest 9.2.0 后重提 | W3 §5.1 |
| GRPO 重训（1753496 + 配对 1753508/1753509） | 奖励 95×1.0 / 65×0.05、均值 0.614、9/20 步有非零方差；14 题 ×4 配对：base 38/56 = 0.679，GRPO 40/56 = 0.714；唯一逐题变化是 `step_is_even` 0.53→1.00，其余 13 题相同 | W3 §5.3 |
| GRPO 留出集（1753788/1753789，REPEAT=5） | base 52/70 = 0.743，GRPO 49/70 = 0.700（−0.043，±0.09 内且方向为负）；`valid_email` +0.20，`retry_delay` −0.40、`read_jsonl` −0.20、`flatten_once` −0.20 | W3 §5.4 |
| 恒错题归因 | 6 题（训练集 4 + 留出集 2）10 次全错；输出全是合法 Python，问题是题面没给返回值/值域/边界契约 | W3 §5.5 |
| GRPO 步数消融（1753946/1753947） | 0 步 0.679 / 0.743，20 步 0.714 / 0.700，40 步 0.679 / **0.686**（训练 / 留出）；40 步奖励 1.0 占比 67.5%，训练集回落、留出集继续降 | W3 §5.6 |
| 真实仓库 pilot | 自带验证 10/10；补 10 条可见失败断言后 VARE `check-tasks` 10/10 `ok=True`（初始失败 + 参考解全过） | W3 §6.1 |

结论：3B/7B 在 Agent 多轮任务上的瓶颈是「不落盘 + 改不对」，但单步修复能力真实存在（base 0.68–0.74）；修复奖励后 GRPO 有真实梯度，在训练题上学会个别单题（`is_even` 0.53→1.00），但同一 adapter 在留出集上 −0.043——**增益不可迁移**，20 步 GRPO 学到的是具体题的修法，不是修复模式。

## 最近一轮作业

作业 **1753788 / 1753789**（`scripts/step_eval.pbs`，`SET=benchmark/generated/step_holdout`、`REPEAT=5`）：**已结束**。

| 组 | 匹配 | pass@1 | mean_score | 目录 |
| --- | --- | --- | --- | --- |
| base | 14 题 × 5 = 70 次 | 52/70 = **0.743** | 0.756 | `201536-step-holdout-base` |
| GRPO 20 步 | 同任务同预算 | 49/70 = **0.700** | 0.715 | `201807-step-holdout-grpo2` |

逐题变化只有 4 题：`valid_email` 0.80→1.00、`retry_delay` 0.80→0.40、`read_jsonl` 0.20→0.00、`flatten_once` 1.00→0.80；其余 10 题完全相同。总差 −0.043（95% 区间 ±0.09）→ **留出集无提升，训练题的 +0.036 不可迁移**（W3 §5.4）。

提交方式变更：`gpu` 队列改为 `from_route_only`，必须 `qsub -q auto_free ... scripts/step_eval.pbs` 才能路由进 GPU；脚本内 `#PBS -q` 已统一为 `auto_free`。

此前一轮 1753508/1753509（训练集 14 题，REPEAT=4）：`185436-step-base4` 38/56 = 0.679、`185438-step-grpo4` 40/56 = 0.714；逐题唯一变化 `step_is_even` 0.53→1.00。

## 测试

```
pytest → 全绿（含 56 任务可解性、生成题校验、SFT/DPO/GRPO 编码与奖励、step-eval、留出集不重叠）
```

## 已知局限

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P1 | 单次运行 | L1 除 base 外每组仅 1 次；W1/W2 基线亦为单次，正式对照以集群 `--repeat 3` 为准 |
| P1 | 后训练结论限 1.5B–3B | 7B 只在采样诊断上测过，未做 SFT/DPO/GRPO 配对 |
| P1 | 生成题与正式任务不同量级 | 单函数小程序，题面提示偏强，只用于采样与 GRPO，不进 `manifest.json` |
| P1 | 单步集题面缺契约 | 6 道恒错题的期望只存在于隐藏测试，模型只能猜；要提分先改题面（W3 §5.5） |
| P2 | 矩阵产物未归档 | 四策略矩阵与新口径全量 `report.json` 留在集群 `~/vare/experiments`，本地只有零散单题报告 |
| P2 | 真实仓库 pilot 未入 manifest | 10 题已通过 `check-tasks`，但未跑完整 Agent 评测，报告 SR 不含这 10 题（W3 §6.1） |

## 下一步（按此顺序）

1. 集群当前不可达（`vanda.nus.edu.sg` DNS 解析失败，2026-12-15 起），需在网络恢复后：拉 SFT/DPO adapter 与 `~/vare/experiments` 历史矩阵报告归档本地，补「结果复算」清单。
2. pilot 10 题纳入 manifest 前需跑一轮完整 Agent 评测（30B direct，10 题 ×1），确认难度落在可区分区间。
3. P2 后续研究：GRPO 泛化只差三件事——任务规格完整性（题面给验收契约）、数据多样性（单步题每族 ≥3 题）、奖励形状（pass@k 加权而非 0/1 + 保底分）；不再单纯加步数。

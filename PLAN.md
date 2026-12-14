# VARE 计划 — W3 起：从策略对照到训练闭环

研究问题：如何通过后训练、可验证反馈与上下文检索，在固定计算预算下提升 LLM Agent 的任务成功率。

阶段目标：把 VARE 从「比较现成 LLM 的 Agent 执行策略」升级为「能构建数据、训练模型并验证 Agent 能力提升」的研究系统。

## 起点（W1–W2 已封存）

四策略对照、等预算复核、强模型上限与基础设施修复的数据和结论见 [REPORT-W1.md](report/REPORT-W1.md)、[REPORT-W2.md](report/REPORT-W2.md)。W3 起的任务清单见下节。

## 任务清单

### P0 — 必须先做

| ID | 任务 | 验收 | 状态 |
| --- | --- | --- | --- |
| P0-1 | Recovery 回滚条件修复：仅在公开通过数**严格下降**时回滚；持平保留当前修改并更新最佳快照；回滚与重验耗时入账 | 新增「持平不回滚」「严格下降回滚」测试；已知退化题 021/039/042/045 回归不劣于 verifier | 已完成（测试齐；退化题回归待集群重跑） |
| P0-2 | Docker 沙箱后端：`runner.sandbox_backend = local/docker`，`--network none`、只读工作区外挂载、CPU/内存/PID 限额、非 root、超时强杀；无 daemon 时显式报错不静默降级 | 命令构造单测通过；daemon 可用时集成测试跑通同一任务；默认仍 `local` | 已完成（task_001 容器内 public 1 / hidden 2） |
| P0-3 | 真实仓库任务：取 RAG 项目固定历史版本造 task_056+，多文件、跨模块、隐藏测试不出工作区；初始失败 / 参考解通过自动校验 | 新任务纳入 manifest 分级；pytest 校验全绿；单题 direct 实跑有轨迹 | 已完成（task_056，30B 实跑公开过隐藏挂） |
| P0-4 | 轨迹数据管线：从 `logs/` + `experiments/` 抽 (任务, 上下文, 工具调用, 执行反馈, 结果) → 清洗、去重、质量标注、train/val/test 划分 | 一条命令产出 JSONL 数据集 + 统计；测试集任务不出现在训练集 | 已完成（`python -m vare data`，60 样本 / 56 任务划分） |

### P1 — 后训练闭环

| ID | 任务 | 验收 | 状态 |
| --- | --- | --- | --- |
| P1-5 | SFT：成功轨迹转工具调用示范（chat template + loss masking），0.5B–3B LoRA | 真实参数更新；Adapter 可加载推理 | 已完成（作业 1742689：12 步 / loss 1.065 / adapter 94M，`--check` 生成通过；W3 §2） |
| P1-6 | SFT 评测：Base vs SFT 的任务成功率、工具调用正确率、无效调用率、Token、未见任务泛化 | 同预算同任务集配对结果 | 已完成·**负向**（L1：base 4/24 → SFT 0/24，只放大调用次数、不落盘；W3 §2） |
| P1-7 | DPO：同任务多候选采样，按执行测试构 Chosen/Rejected | 偏好对一致性检查通过；真实 DPO 训练 | 已完成·**负向**（45 对离策略偏好，L1 1/24 vs base 3/24；W3 §3） |
| P1-8 | GRPO：可执行测试作奖励，多候选采样，监控奖励分布/KL/长度/Reward Hacking；先做 on-policy rejection sampling（学生自采成功轨迹再 SFT） | 真实 GRPO 参数更新 + 稳定性分析 | 进行中：拒绝采样 RFT 不可行已定稿；奖励缺陷修复后 base 单步 9/14、GRPO 20 步奖励均 0.614（9/20 步有方差），adapter 20/28 vs base 19/28，repeat 4 配对复核中（W3 §4–5） |
| P1-9 | 统一后训练评测：Base / SFT / DPO / GRPO 固定模型、任务、预算、测试集；先用 L1（3B base 4/24）做校准 | 权重、配置、原始结果齐备可复算 | 进行中（L1 六组已跑；单步校准集 base vs GRPO 补跑中） |

### P2 — Benchmark 与上下文

| ID | 任务 | 验收 | 状态 |
| --- | --- | --- | --- |
| P2-10 | AI 生成 Benchmark：强模型生成任务/初始代码/参考解/测试，自动执行 + Mutation Testing + 去重 + 人工抽样 | ≥30 个有效任务，答案不泄漏 | 已完成（30/30 `ok=True`、重复对 0；生成题不进 manifest；W3 §6） |
| P2-11 | Context Engineering：Naive / BM25 / Agentic / Repository-aware 检索消融，统一上下文 Token 预算 | 召回率、成功率、Token、成本四维对比 | 待启动 |
| P2-12 | Adaptive Compute：何时 Verify / Retry / Rollback / Escalate / Stop | 固定预算下成功率与成本不劣于静态策略 | 待启动 |
| P2-13 | 跨模型泛化：不同规模模型同 Benchmark 的策略收益与能力关系 | 至少 3 个规模档配对 | 待启动 |

### P3 — 交付

| ID | 任务 | 验收 | 状态 |
| --- | --- | --- | --- |
| P3-14 | 可复现流水线：SFT/DPO/GRPO 训练 + Agent 评测一键复跑 | 干净环境按 README 复现 | 待启动 |
| P3-15 | 整理 Benchmark、训练数据、配置、Adapter、运行指南 | 仓库自洽，无缺失引用 | 待启动 |
| P3-16 | 消融、置信区间、失败案例（≥3 例）、技术报告（含 W2 实验归档） | 报告数据可回溯到 `experiments/` | 进行中（[REPORT-W1.md](report/REPORT-W1.md)、[REPORT-W2.md](report/REPORT-W2.md) 已归档前两周；[REPORT-W3.md](report/REPORT-W3.md) 覆盖 W3–W5：SFT/DPO/采样诊断/GRPO/Benchmark 生成，结论可回溯到作业号与 `report.json`） |

## 交付优先级（GPU 窗口内）

1. 统一口径评测（base / SFT / DPO / GRPO），同任务、同预算、可复算。
2. Adapter、训练配置、数据划分与随机种子存档。
3. 失败案例 ≥3 例与报告数据表，正负结论都要留证据。

## 执行顺序

P0-1 → P0-2 → P0-3 → P0-4 → P1-5 → P1-6 → P1-7 → P1-8 → P1-9 → P2-10 → P2-11 → P2-12 → P2-13 → P3-14 → P3-15 → P3-16

每项：读现状 → 最小改动 → 写测试 → 跑 pytest → 留运行证据 → 更新 STATUS → 勾选本表 → Git 提交，然后自动进入下一项。

## 约束

- 繁重长时任务走 Vanda/Atlas，本地只做 mock 冒烟与单题抽查。
- 训练资源不足时缩小模型与任务规模，并记录降级原因。
- 不用测试集调参；不伪造结果；失败实验保留原始记录。
- 预算超支是正常终止状态（`max(0, ...)` 夹断 + 单独记 overrun），不抛异常；单任务异常不中断整批。
- 训练/验证/测试按任务来源隔离，隐藏测试永不落入工作区。
- 报告区分「总预算相同」与「实际消耗相同」两个口径。
- 暂停扩大 3B SFT/DPO 规模、暂停生成相似单函数题、暂停调 prompt/温度；暂缓新研究支线，先把已有结论与产物收口。

## 阶段门槛

- P0-1 未修完不重跑 recovery 矩阵（否则结论不可信）。
- 无 Docker 后端不接 AI 生成任务（不可信代码必须隔离）。
- 轨迹数据质量未抽查通过不启动 SFT；偏好对不一致不启动 DPO；奖励不可验证不启动 GRPO。
- 生成 Benchmark 未独立验证不纳入最终测试集。

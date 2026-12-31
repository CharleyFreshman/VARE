# VARE

**Verifiable Agentic Reliability & Evaluation** — 一个可复现的 LLM Coding Agent 评测与后训练平台。模型通过工具调用搜索/读取/修改代码、在隔离工作区跑测试，全过程落轨迹并可复算。

它要回答一个问题：**在固定计算与 Token 预算下，策略、可验证反馈、上下文、后训练与外部记忆各自能把 Agent 的任务成功率推高多少，瓶颈又在哪里。**

规模：96 道可验证任务（w3 套件 56 道 L1–L4 + 记忆迁移集 40 道 5 族）｜ 3 个模型档（1.5B / 3B / 30B，另含 550B 强模型对照）｜ 10 个 LoRA adapter ｜ 325 项单元测试 ｜ 所有结论都能从 `logs/` + `experiments/` 复算。

## 主要结论

1. **模型能力是主约束，不是策略。** 同一 10 题、同一 harness：550B direct 成功率 **0.600**，30B direct **0.333**，跨模型差 +0.267；而四种策略之间的最大差距只有 0.133。模型够用时，策略拉不开差异。
2. **验证反馈是唯一稳定正收益的策略。** 等预算下 `verifier` 0.400 / `recovery` 0.400 / direct 0.333 / `retry` 0.267——`retry` 的收益在预算跨轮扣减后归零，说明「重采样红利」原本是「多预算红利」。旧口径 31 题配对实验里 `verifier` +0.247（95% CI [+0.140, +0.366]，14 胜 0 负），无效调用率减半、墙钟只有 retry 的 55%。
3. **小模型的 Agent 多轮后训练全负向。** 3B 上 SFT 和 DPO 在 L1 上分别 0/24 与 1/24，拒绝采样同样无解——三次训练都只是放大了「工具调用次数」，没有改善「改对并落盘」这个核心行为。
4. **单步 GRPO 学不到可迁移的修复模式。** 修掉「奖励恒为保底分」的实现 bug 后，单步 pass@1 从 0.05 恢复到 0.643，但增益只存在于训练题；把题集重建为 5 族 × 3 档 15 题（难度与组内方差都修好）、再做 `dense` vs `sparse` 奖励消融后，同族/跨族留出仍是 +0.013 / −0.040 / −0.029，全部落在噪声内（同配置两次训练差 0.08）。数据量、族覆盖、奖励形状三条路逐一排除，瓶颈落在能力上限与实验信噪比。
5. **题面契约是最便宜的单点杠杆。** 6 道恒错题补上输入/输出/边界契约后，5 道从 0.05 直接到 1.00——失败原因是「没写清验收标准」而不是「模型不会」。代价同样明确：补契约会把训练集推到 0.986 饱和，此后必须重做数据难度。
6. **外部记忆注入没有稳定增益，按任务族门控之后也没有。** 40 题迁移集（5 族，构建/留出各 20）上三臂配对 n=20 时 `evidence_guided` 与 `no_memory` 同为 7/20；扩到 20 题 × 3 重 = 60 对做 Family-Gated（只对 state-machine / contract 注入）后 gain=0.000、负迁移 13.3%，门控族 +0.083（p=0.73）落在对照族 −0.056 所示的噪声带内。唯一可复现的信号是 state-machine 族两次独立实验都从 0 涨到 3，但 3/12 不足以支撑机制结论；cache / permissions 族注入后直接归零。记忆臂唯一的稳定收益是 Token（省 5–13k/题）。

更重要的是方法层面：**任何策略/训练增益都必须跟「同题、同预算、多次重复」的对照比，否则很容易把预算差异或题面差异误读成方法收益。** 本项目的每份报告都按这个口径重算过，包括被推翻的早期结论。W4 还留了一个具体实例：Family-Gated 在 21 对子集上曾给出 +0.238（5 胜 0 负，p=0.062）的正向苗头，补满 24 对后回落到 +0.083，全量 60 对则归零。

## 项目构成

| 层 | 内容 |
| --- | --- |
| 可验证 harness | 四个工具（搜索/读/改/执行）+ git 沙箱 + 可选 Docker 后端（禁网、只读根、CPU/内存/PID 限额）+ 公开/隐藏双层测试（隐藏测试永不进工作区）+ 步数/Token/费用/墙钟四类预算 + 四种策略（direct / retry / verifier / recovery） |
| 评测基准 | 56 题 `w3` 套件（L1–L4）+ AI 生成题管线（参考解变异造缺陷，自动校验初始失败/参考解通过/变异被杀死/去重）+ 真实仓库 pilot 10 题 + 记忆迁移集 40 题（5 族，构建/留出各 20，逐题校准到 30B 可测带）；各套件独立，不混算口径 |
| 外部记忆 | SQLite 存储 + 证据 JSON + 适用性硬过滤（任务族/角色/时间窗）+ 证据巩固（candidate→verified）+ BM25 检索 + 三/四臂配对实验脚本（No Memory / Raw Episodic / Evidence-Guided / Family-Gated） |
| 后训练 | SFT（chat template 逐轮损失掩码 + LoRA）、DPO（TRL，偏好对由成功/失败轨迹构造）、拒绝采样、GRPO（单步修复 + 可验证奖励，`dense`/`sparse` 两种形状）；adapter 的基座/超参/种子/复现命令见 [adapters/MANIFEST.md](adapters/MANIFEST.md) |
| 可复算性 | 每次运行唯一 `run_id`，`logs/` 存逐事件轨迹，`experiments/` 存每任务成败、Token、成本、墙钟与汇总指标；失败运行同样保留 |

## 30 秒跑起来

```bash
python -m pip install -e ".[dev]"
python -m vare doctor                                       # 环境与密钥自检（永不回显密钥）
python -m vare run --task task_001                          # 单任务：沙箱 + Agent + 公开/隐藏验证
python -m vare evaluate --suite smoke --smoke                # 5 题冒烟，验证 harness 本身（约 1 分钟）
pytest                                                      # 单元测试 + 56 题可解性校验
```

接模型用 `-c configs/nim.yaml`（NVIDIA NIM 免费额度，30B）；不烧 API 可用 `--mock` 脚本化 MockModel 离线跑通全流程。完整命令、配置项、训练与集群作业见 [report/MANUAL.md](report/MANUAL.md)。

看结果跑 `python visualization/build.py`，生成离线仪表盘（策略矩阵、记忆配对、实验清单）、W4 记忆研究分析页（Wilson 95% 置信区间、反事实网格、负迁移明细、分族收益）与逐次运行回放页到 `visualization/out/`，浏览器直接打开 `index.html` 即可，不依赖网络与后端。在线版部署在 GitHub Pages：<https://charleyfreshman.github.io/VARE/>（W4 分析页 `/w4.html`）。W4 的实验轨迹用 `python visualization/fetch_traces.py` 从集群取回 `logs/` 后，负迁移表中的「回放」链接即可逐步骤查看工具调用、注入的记忆 ID 与最终结果。

## 实验证据

| 交付 | 规模 | 一句话结论 |
| --- | --- | --- |
| [W1](report/REPORT-W1.md) | 30B × 10 题 × 1 次 | 10/10 全过，说明题目对强模型过易，促成本题集加难 |
| [W2](report/REPORT-W2.md) | 31 题 × 4 策略 × 3 次 = 372 次；等预算复核 120 次；550B 强模型 120 次 | 模型能力 > 策略；`verifier` 稳定正收益；`recovery` 的回滚条件暴露设计缺陷（W3 已修并 4/4 回归） |
| [W3](report/REPORT-W3.md) | SFT / DPO / 拒绝采样 / GRPO 10 个 adapter；单步 4 套题；生成 30 题；真实仓库 pilot 10 题 | 小模型多轮后训练全负向；单步 GRPO 无迁移；奖励与题面两项排除后，瓶颈是能力上限与信噪比 |
| [W4](report/REPORT-W4.md)（已收口） | 记忆 Module MVP（46 项单测）+ 5 族 40 题迁移集 + 三臂配对 n=20 + Family-Gated Memory 验证（20 题 × 3 臂 × 3 重 = 180 runs） | 记忆无整体增益：三臂 n=20 时 `evidence_guided` 与 `no_memory` 同为 7/20；Family-Gated 在 60 对配对下 gain=0.000、负迁移 13.3%，门控族 +0.083（p=0.73）落在噪声带内。唯一稳定信号是 state-machine 族两次实验均为 0→3/0→3，但 3/12 不足支撑结论。按计划冻结，转 CML 前止步 |

所有数字来自 `experiments/*/report.json` 与集群训练日志，含全部负向结果（详见 [STATUS.md](STATUS.md) 与 [W3 §8.1](report/REPORT-W3.md)）。

## 代码结构

```
vare/
  agent/          模型适配器、四工具、Agent Loop
  runner/         任务 schema、git 沙箱、pytest Verifier、策略层、任务编排
  execution.py    执行后端 local / docker
  serve.py        OpenAI 兼容本地推理服务（transformers + LoRA，供配对评测）
  evaluation/     指标汇总与报告
  data/           轨迹 → SFT 数据集；成功/失败 → DPO 偏好对
  train/          SFT / DPO / GRPO
benchmark/        56 题 w3 套件 + generated/（生成题与单步集）+ 真实仓库 pilot
scripts/          矩阵对照、训练与评测作业（PBS）、单步题生成
adapters/         10 个 LoRA adapter + MANIFEST（本地 7 个）
report/           W1 / W2 / W3 实验报告
report/MANUAL.md    完整操作手册
```

## 深入阅读

- [STATUS.md](STATUS.md) — 当前状态、已完成项索引、剩余待办
- [report/MANUAL.md](report/MANUAL.md) — 安装配置、四策略与执行后端细节、数据管线、训练/评测作业、Benchmark 分级、指标与预算口径
- [report/REPORT-W1.md](report/REPORT-W1.md)｜[W2](report/REPORT-W2.md)｜[W3](report/REPORT-W3.md) — 完整数据、配对置信区间、消融与失败归因
- [adapters/MANIFEST.md](adapters/MANIFEST.md) — 每个 adapter 的训练配方与对应结论

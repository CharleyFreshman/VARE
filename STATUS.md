# STATUS

**当前阶段**：W3→W4 — P0 全部完成（含 Recovery 四题回归 4/4）；P1-5/6/7 已跑完并给出**负向结论**（3B 上 SFT 与 DPO 都不如 base）；L1 校准集证明 3B base 本身能解 4/24，后训练把成功率压到 0/24 与 1/24；P2-10 已收满 30 题并全量复核通过
**最近更新**：2026-12-13
**计划**：[PLAN.md](PLAN.md)　**W1 详细报告**：[report/REPORT-W1.md](report/REPORT-W1.md)

## W3 起步产出（2026-12-11）

| 项 | 内容 | 证据 |
| --- | --- | --- |
| P0-1 Recovery 回滚条件 | 只在公开通过数**严格下降**时回滚；持平视为有效改动，保留并 `commit` tie 快照；回滚与回滚后重验耗时计入墙钟 | `tests/test_strategy.py::test_recovery_keeps_changes_when_passed_ties`、`test_recovery_rolls_back_regression` |
| P0-2 Docker 执行后端 | 新增 [vare/execution.py](vare/execution.py) 与 [docker/sandbox.Dockerfile](docker/sandbox.Dockerfile)；`runner.sandbox_backend=local/docker`，容器内 `--network none`、`--read-only` + tmpfs `/tmp`、`--cpus/--memory/--pids-limit`、`no-new-privileges`；Verifier 与 `run_tests` 共用；daemon 缺失直接抛 `DockerError`，不降级 | `tests/test_execution.py`（含 daemon 可用时真跑容器）；docker 后端实跑 task_001：public 1 / hidden 2，success=true |
| P0-3 真实仓库任务 | [task_056](benchmark/tasks/task_056/task.json)：RAG 事实核查项目冻结快照（parsing/bm25/locate/judge/pipeline 五模块 + 4 篇语料），三处跨模块缺陷；manifest 56 题，L4 13 题 | 初始公开测试失败、参考解公开+隐藏全过（`tests/test_benchmark.py`）；真实 30B direct 实跑：公开过、隐藏挂（只修了两处，未发现 BM25 IDF 无 `1+` 平滑），13 步 / 63.5k Token / 157s |
| P0-4 轨迹数据管线 | `python -m vare data`：trajectory.jsonl 还原 chat 消息（tool_call_id 对齐）→ 清洗（无工具调用 / harness_error / 全无效 / 轨迹残缺）→ 按任务内容去重 → 质量标注 success/partial/failure → 按任务哈希划 train/val/test | 本地 61 条真实轨迹产出 60 样本（success 30 / partial 7 / failure 19 / unknown 4），train 42 任务、val 7、test 7；`tests/test_dataset.py` 7 项全绿 |

**P0-1 回归（2026-12-12 完成）**：退化题 `021/039/042/045` × recovery（NIM 30B，3 轮上限）**4/4 全过**——021 1 轮 / 39 1 轮 / 42 2 轮（撞 max_steps 仍 hidden 通过）/ 45 1 轮，`invalid_call_rate` 0.0，报告 `experiments/20261212-215041-w1-recovery/report.json`。修复前同四题成功率为 0–0.33，确认「公开通过数持平不回滚」修复有效。仍是单次运行，正式结论需 ×3 重复。

## 后训练（P1，2026-12-12）

| 项 | 内容 | 证据 |
| --- | --- | --- |
| P1-5 SFT 实跑 | 集群 `~/vare_train`（torch 2.14.1+cu126 / transformers 5.27.1 / peft 0.22.0），数据 `python -m vare data` 从 `~/vare/logs` 1196 条轨迹构建（784 样本，success 109），按 success 过滤训练 61 条 | 作业 1742689（A40）：12 步 / 3 epoch，train_loss 1.232→0.9355（均值 1.0653），156s，token 97,923（label 31,486）；adapter `~/vare2/adapters/qwen25-coder-1.5b-sft`（94M），`--check` 加载生成通过 |
| P1-6 SFT 评测 | 本地 OpenAI 兼容服务（`vare/serve.py`，base / +LoRA 同一端口协议）+ L2+L3 共 19 题 × 12 步预算配对。3 epoch（12 步）与 10 epoch（40 步，loss 0.764）两档 | 10 epoch 配对：base 0/19、tool_call_accuracy 0.000（3 次调用全无效）、avg_steps 1.10、1564 Token/题；SFT 0/19、accuracy 0.909（11 次调用 10 次有效）、avg_steps 1.42、3068 Token/题。19 题里 12 题 0 次工具调用、`stop_reason` 全为 completed → SFT 学到格式，没学到「先查再改」的行为 |
| P1-6c 修复渲染后 1.5B 配对 | 训练与推理的 `arguments` 渲染统一（`vare/chatml.py`），JSON 解析 `strict=False`；3 epoch 重训（12 步，loss 1.101，151.6s，adapter `qwen25-coder-1.5b-sft-fix`），同 19 题 × 12 步 | base 0/19、调用准确率 0.538、无效 0.462、0.68 调用/题、2624 Token/题；SFT 0/19、0.556、0.444、5.68 调用/题、5177 Token/题。工具调用从旧版 11 次/19 题升到 **108 次**、零调用基本消失，但 **SFT 19/19 题 diff=0**（base 也只有 task_037 写了 13 行）→ 1.5B 学会「查一下→总结结束」，从不落盘；瓶颈是「不会写」，不是工具格式 |
| P1-6b 3B 配对评测 | `Qwen2.5-Coder-3B-Instruct` 同 19 题 × 12 步；训练 40 步（loss 0.747，13:56），adapter `qwen25-coder-3b-sft-e10`；新解析器（认 json 代码块与裸 JSON） | 作业 1744664：base 0/19、调用准确率 0.623、无效 0.378、avg_steps 2.47、4.05 调用/题、7369 Token/题；SFT 0/19、0.622、0.378、avg_steps 3.95、11.42 调用/题、13.5k Token/题。逐题 diff：base **19/19 题 diff=0**（只读不写）；SFT 只有 3/19 题真的写进文件（025 30 行、031 10 行、047 47 行），公开测试全挂。无效调用主因是 `edit_file` 的 `new_string` 里直接写裸换行 → `Invalid control character`，不是工具名错。**3B 不缺工具格式（0.62），缺「改对代码」，SFT 只是把调用量从 4.05 推到 11.42、Token 翻倍**；`task_033` 撞 16 步上限、`task_025` 单题 10 万 Token |
| P1-7 DPO 偏好数据 | 新增 [vare/data/preference.py](vare/data/preference.py)：同任务 success → chosen（优先 Token 少）、partial/failure → rejected（partial 优先作难负例）；prompt 必须逐字一致；每任务上限 4 对、单对 ≤12000 字符；CLI `python -m vare pref` | 集群 784 样本 / 36 任务，`--splits train --max-pairs 8` → **45 对 / 9 任务**；丢弃 `other_split 216 / no_positive_task 10 / too_long 9 / no_negative_task 3`；rejected 里 `failure 43 / partial 2`；avg 字符 chosen 3898 / rejected 1700。局限：可用正样本只有 9 个训练任务，规模小且 chosen 出自 30B 教师，属离线（离策略）偏好 |
| P1-7b DPO 训练 | 新增 [vare/train/dpo.py](vare/train/dpo.py)（TRL 1.20 `DPOTrainer`，LoRA 从 SFT adapter 续训、`ref_model=None` 走 PEFT 隐式参考、beta 0.1、bs1×accum8、max_len 4096）与 `scripts/train_dpo.pbs`；集群装 `trl 1.20.0`（不降级现有依赖）；CPU 随机小模型冒烟先跑通：4 对 / 2 步 / loss 0.6931 | 作业 1744919（3B，`ADAPTER=qwen25-coder-3b-sft-fix-e10`）：45 对 / 2 epoch / 12 步 / 155.2s，train_loss 0.3959，`rewards/accuracies` 0.625–0.875、`rewards/margins` 2.1–4.1（偏好对确实在被学），adapter `qwen25-coder-3b-dpo` |
| P1-6d 3B SFT 修复版评测 | 作业 1744870 重训（10 epoch / 30 步 / loss 0.8145 / 614.7s），作业 1744920 同 19 题 × 12 步配对 | base 0/19、`tool_call_accuracy` 0.627、无效 0.373、1.95 步、3.53 调用/题、4795 Token/题、1/19 写文件；SFT 0/19、**0.453**、**0.547**、4.58 步、**34.5 调用/题**、23.4k Token/题、2/19 写文件、2 题撞 max_steps。**修复渲染后 SFT 比旧版更差**（旧版 0.622 / 11.4 调用），学到的只是「更频繁调用」，有效调用率反而掉 |
| P1-7c DPO 评测 | 作业 1744921：同一 19 题 × 12 步，DPO 与它自己的 base 配对 | base 0/19、0.616、0.384、2.74 步、3.84 调用/题、7313 Token/题、3/19 写文件；DPO 0/19、0.588、0.412、**7.00 步**、21.8 调用/题、23.9k Token/题、**0/19 写文件**、6 题撞 max_steps。**DPO 负向**：chosen 是 30B 的长轨迹，学生只学到「多轮不停」，越发不落盘 |
| P1-6e 闭环数据过滤重训 | 数据集新增 `--max-steps N` / `--closed-loop`（同时出现 `edit_file` 与 `run_tests` 才保留），把 30B 的长多轮轨迹挡在训练集外：`--max-steps 12 --closed-loop` 下 1196 条轨迹剩 137 条（success 51，丢弃 `not_closed_loop` 560 / `no_tool_calls` 410 / `too_many_steps` 87） | 作业 1747376：3B，`success` 过滤后只 **22 条**样本 × 10 epoch = 20 步，loss 1.149→0.779（均值 0.915，grad_norm 0.31–0.50），428.6s，adapter `qwen25-coder-3b-sft-cl12`；`tests/test_dataset.py` 新增两项过滤测试，全部 260 项测试通过。L1 配对（作业 1747406）：base 4/24、6/24 写文件、0.741 准确率、3.08 步、3.38 调用/题；闭环 SFT 仍 **0/24**、2/24 写文件、2.75 步、14.3 调用/题，in-sample 的 task_006/010 也没改文件 → **数据过滤不能解决 SFT 负向** |

## L1 校准（3B，2026-12-13）

L2+L3 19 题对 3B 全员 0 分，无法区分 base/SFT/DPO。改用 L1（24 题，30B 恒过、3B 非恒过）做校准集，同 `direct`、16 步预算、各单次运行：

| 模型 | 成功 | 写文件题数 | tool_call_accuracy | 无效调用率 | 平均步数 | 调用/题 |
| --- | --- | --- | --- | --- | --- | --- |
| base（`qwen25-coder-3b-l1-base`） | **4/24 = 0.167** | 8/24 | 0.845 | 0.155 | 2.21 | 2.42 |
| SFT（`…-sft`，修复版 e10） | **0/24 = 0.000** | 2/24 | 0.678 | 0.322 | 5.92 | **25.0** |
| DPO 配对的 base（`…-dpo-l1-base`） | 3/24 = 0.125 | 4/24 | 0.721 | 0.279 | 2.08 | 2.54 |
| DPO（`…-dpo`） | **1/24 = 0.042** | 1/24 | 0.533 | 0.467 | 3.71 | 18.8 |
| 闭环 SFT 的 base（`…-cl12-base`） | 4/24 = 0.167 | 6/24 | 0.741 | 0.259 | 3.08 | 3.38 |
| 闭环 SFT（`…-cl12-sft`，22 条 success 训练） | **0/24 = 0.000** | 2/24 | 0.713 | 0.287 | 2.75 | 14.3 |

- 报告：`experiments/20261213-100524-w3-base-direct-L1`、`20261213-103248-w3-sft-direct-L1`、`20261213-104049-w3-base-direct-L1`、`20261213-110318-w3-dpo-direct-L1`、`20261213-115201-w3-base-direct-L1`、`20261213-122102-w3-sft-direct-L1`
- **闭环数据也没能救回 SFT**：训练集只剩 22 条 success（含 in-sample 的 task_006、task_010 成功轨迹），重训后仍 0/24，且这两道 in-sample 题都没写文件（4 次调用就收尾）——模型连训练样本里的「改文件」行为都没复现，说明 22 条样本 × 20 步的 LoRA 只够扰动基座、不够塑形；三次 base 运行稳定 4/24（4/4/4），SFT 三次全 0，差距不是抖动
- **后训练在 3B 上净损失**：base 4 题（002/006/010/011，2–4 步、4–5 次调用直接改对单个文件）SFT 全丢，且这 4 题 SFT 一次都没写文件（002 用 19 次调用、006 22 次、011 16 次、010 撞 16 步上限）；DPO 只保住 006，丢 007（1 步 0 调用直接收尾）与 022（61 次调用仍 diff=0）
- 四次 base 运行 4/4/4/3（0.167/0.167/0.167/0.125）说明单次运行抖动 ≈0.04，但 SFT 0/24、DPO 1/24 与该量级不重叠，方向性结论成立
- 失败机理一致：训练数据里 chosen/成功轨迹来自 30B 的长多轮轨迹，学生学到「反复调工具/多轮不停」，而丢掉「小改动一次落盘」的能力；`write` 相关行为在偏好对里从未成为区分项；过滤成长度 ≤12 步的闭环轨迹后调用量从 25 降到 14、仍不落盘
- 评测口径统一：六组同任务集、同 `direct` 策略、同 16 步 / 200k Token / 600s 预算，仅模型/adapter 不同；除 base 外每组仅一次运行（base 三次：4/4/4）

**下一步（P1 修正方向）**：SFT/DPO 的离线教师轨迹路线在 3B 上已确认不可行，不再加数据量重跑；转 **on-policy rejection sampling**——用 3B base 在 L1 上采样多条轨迹（`--strategy verifier --repeat K`，temperature>0），只留通过隐藏测试的轨迹重训（lr 2e-5、2 epoch，避免覆盖基座），仍以 L1 4/24 作为不劣化基线；若采样不到足够成功轨迹，直接进 GRPO（奖励=公开+隐藏测试通过数）。

## P2-10 Benchmark 生成（2026-12-12）

| 项 | 内容 | 证据 |
| --- | --- | --- |
| 可用出题模型 | NIM 免费目录 33 个模型里通用模型基本是 reasoning 型：`nemotron-3.5-lightning-30b-a3b`、`z-ai/glm-5.3-flash` 把 2048 token 全花在思考上、content 为空；`gemma-3-*`、`starcoder2-15b` 直接 404 | 逐个探测：`poolside/laguna-xs-2.1`（0.7s、无 reasoning）、`nvidia/nemotron-3.5-bolt-e4b`、`minimaxai/minimax-m3.1-flash`、`thinkingmachines/inkling-2-*` 可用 |
| 首轮试跑（laguna-xs） | 3 题 × 3 次：接受 1 题（初始失败 + 参考解通过 + 变异 2/3 杀死），弃用 2 题，均为 `initial_fail=False`——模型写的「缺陷代码」能过它自己的公开测试 | 规格从 2048 抬到 4096 token 后 JSON 不再被截断（此前 `Expecting ',' delimiter` 是截断导致） |
| 构造方式改为变异注入 | `generator.inject_bug`：用参考解的单点变异生成初始代码，要求公开测试至少挂一条，`initial_fail` 由构造保证；失败反馈区分「公开测试太弱」与「参考解不过」 | `tests/test_generator.py` 新增 2 项（模型初始代码本身正确时仍能构造出失败仓库；公开测试太弱时返回 False 而不是伪造缺陷），生成器相关 11 项全绿 |
| 变异注入后试跑 | 同一模型、同一提示，4 题 × ≤3 次：**接受 4 / 弃用 0 / 重复 0**（改造前 3 题只接受 1 题） | 抽样 `gen_87553_02_0`（LRU+TTL，hard）：初始代码是参考解 `ttl <= 0` → `ttl < 0` 的单点变异，公开测试 3 条边界断言，变异被杀；描述是现象+验收，不含修法 |
| 首批 10 题实跑 | 接受 **7/10**，弃用 3（1 例参考解过不了自己的公开测试、1 例公开测试太弱导致 `initial_fail=False`、1 例解与测试不一致）；`check-tasks` 独立复核 7/7 `ok=True`，Jaccard 去重无重复对 | `benchmark/generated/tasks/`（不进 manifest）：`gen_87769_01_2`…`gen_88509_09_1`，每题的初始失败/参考解/变异三项均通过 |
| 失败尝试残留修复 | 此前只搬走「最后一次」失败尝试，前面几次留在 `tasks/` 里被 `check-tasks` 当成任务校验（首批复核出现 15 个目录 / 8 个 `ok=False`）；改为**每次失败立即移入 `_rejected/`** | `tests/test_generator.py::test_failed_attempts_move_out_of_tasks_dir`（1 次失败 + 1 次成功后 `tasks/` 只剩 1 个、`_rejected/` 1 个）；清理后复核 7/7 通过 |
| 扩到 30 题（已完成） | 第二批 20 题收 19 题；`check-tasks` 复核 **25/25 全部 `ok=True`**，但跨批次出现 4 对重复（`24383/90065` 1.0；`24978/88389` 0.842；`24978/91405` 0.882；`88389/91405` 0.833）→ 每个重复簇保留最早一题，移走 3 题后 **22 题** | 生成器原来只在单批次内查重，现改为**与 `tasks/` 里已有任务比对 Jaccard**，命中即移入 `_rejected/` 并反馈「换主题」；`test_duplicate_of_existing_task_is_rejected` 通过，生成器相关 10 项全绿 |
| 收满 30 题并全量复核（2026-12-13） | 第三批 8 题收 7（1 题参考解隐藏测试不过被弃），累计 **30 题**；`python -m vare check-tasks --dir benchmark/generated`：**30/30 `ok=True`**（初始失败、参考解公开+隐藏全过、变异被杀 1–4 个），**Jaccard 重复对 0** | 目录 `benchmark/generated/tasks/`（30）、`_rejected/`（76 次失败尝试）；人工抽样 `gen_91644_10_0`（退避表，单点变异 `<=0`→`<0`，隐藏测试覆盖 base=1 与负数）符合「现象+验收、不写修法」要求。局限：题面多为单函数小程序，与 `benchmark/tasks` 的真实多文件任务不同量级，且部分描述点名了失败输入（提示偏强） |


## 能力落地（全部已实现并测试通过）

- **策略层** `vare/runner/strategy.py`：`--strategy direct/retry/verifier/recovery`，同一套 harness、同一预算
  - `retry`：失败重置到 git 基线重跑，最多 `max_rounds` 轮，不给反馈
  - `verifier`：每轮跑公开测试，失败摘要回灌同工作区续修
  - `recovery`：verifier + 最佳快照跟踪；公开通过数**严格下降**判退化，`git rollback` 回最佳快照并重诊断，持平保留改动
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
pytest  →  252 passed / 1 skipped（单元测试 + 56 任务初始失败/参考解通过校验 + 分级数量校验 + Docker 后端命令构造 + SFT/DPO 编码与偏好对校验）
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
12. **Recovery 持平误判退化**：通过数持平（甚至换了另一题修好）也触发 rollback，丢掉当轮有效改动；修为仅严格下降才回滚，持平 `commit` 新快照保留改动（`test_recovery_keeps_changes_when_passed_ties`）
13. **无内核级隔离**：只有目录 + git + 路径白名单；修为新增 Docker 后端（禁网、只读根、限额、非降级），默认仍 `local`

## 已知局限

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P1 | 存量基线均单次 | W1/W2/W3 基线为单次运行，正式对照以集群 `--repeat 3` 矩阵为准 |
| P1 | 修复后 recovery 未重跑 | 回滚条件已修，但 021/039/042/045 的回归验证与全量矩阵重跑未做，旧结论不能直接当新结论用 |
| P1 | Docker 后端仅本地验证 | 容器跑的是 `vare-sandbox`（只装 pytest），集群节点未接 Docker；任务依赖第三方库时不适用 |
| P1 | DPO 偏好数据规模小 | train 划分只有 9 个任务同时有成功与失败轨迹（45 对），且 chosen 出自 30B 教师、学生是 3B，属离策略偏好；结论只能说明「链路通、方向是否有效」，不能当作 DPO 有效性的定论 |
| P2 | 强模型只跑了 10 题 | 结论推广到全 56 题需弱/强模型各跑全量，NIM 免费额度是否撑得住未验证 |
| P2 | Benchmark 仍偏小 | 只有 task_056 一道真实仓库任务，其余仍是单文件微任务 |

## 下一步

1. **评测集难度校准（已提交 1747091 / 1747092）**：3B base/SFT/DPO 三者在 L2+L3 上全是 0/19，这套题对 3B 过难、无法区分后训练效果。改跑 `LEVELS=L1`（24 题）：base+SFT 与 base+DPO 两组配对，先确认 base 有非零成功率，再谈 SFT/DPO 是否涨点
2. 若 L1 上 SFT/DPO 仍无增益：结论定稿为「1.5B–3B 无法完成多文件修复」，后训练改做 SFT 数据质量（只保留「读→改→跑测试」闭环轨迹，剔除只读不写）或换 7B 级基座
3. DPO 若要再试：改成在线拒绝采样（同任务多候选 + 公开测试，正负都来自学生自己的分布），并把 chosen 长度限制在 ≤1.3× rejected，避免学成「多轮不停」
4. GRPO（P1-8）：奖励 = 公开测试通过 + 工具调用合法；先在小规模、base 有非零成功率的题上跑
5. `REPORT-W2.md` 与 W3/W4 报告合并到 P3-16 统一写，数据已在 STATUS 存档

## on-policy 采样诊断（2026-12-13）

目标：用 3B base 自己在 AI 生成题上采样，只留通过隐藏测试的轨迹做 RFT（P1-8 前置）。

| 批次 | 设置 | 结果 |
| --- | --- | --- |
| 1747742 | 30 题 ×4、temp 0.8、无后缀 | **0/120**；62% 轨迹 0 次工具调用（直接把修复代码贴进回复），avg 1.37 调用/题，无效 0.44 |
| 1747891 | 30 题 ×1、temp 0、无后缀（基线） | **1/30**；仍 62% 零调用 → 温度不是唯一原因，题面缺「用测试验证」指令 |
| 1748114 | 6 题 ×4、temp 0.3 + `goal_suffix` | **2/24**；调用 1.37→**4.71**/题，无效 0.44→**0.16**，steps 1.57→4.92 |
| 1748175 | 30 题 ×6、temp 0.3 + 后缀 | **5/180（2.8%）**，成功仅集中在 3 题（24804、28023×2、90976×2）；调用 5.26/题、无效 0.284 |
| 1748947 | 新增 11 道 `--difficulty easy` 题 ×6 | **0/66**，公开通过 0；调用 4.73/题、无效 0.263，只有 20/66 轨迹真正 `edit_file` |

- 生成器难度原本写死 `index % 3 == 2 → hard`，其余 medium；新增 `generate --difficulty easy`（提交 `f8df779`），easy 批次接受 **11/43** 次尝试，`check-tasks` **11/11 ok=True**、重复对 0
- `agent.goal_suffix`（默认空，配置统一填「请先运行测试确认失败原因，修改代码后再运行测试验证」）已进 harness（提交 `ef6b081`），不动 task.json
- 无效调用主因不是 JSON 换行，而是**凭空猜文件名**：`文件不存在: cache.py / your_file.py / src/...`、`路径不存在: src`。已改为报错附带工作区文件清单（提交 `b28dd34`）
- L1 带后缀重测基线（1748961）：base **3/24（0.125）**、调用 **5.83**/题、无效 0.279；无后缀旧口径 4/24、2.42 调用/题 → 后缀把调用量翻倍但成功率在噪声内。另有一次 1748948 全 24 题 `model_error`（connection refused，serve 早死），该报告作废
- 结论（暂）：3B 在生成题上的瓶颈是「不落盘 + 猜错文件名 + 改不对」，成功率 0–3%，单轮 180 次采样拿不到 RFT 所需的 ~15–20 条成功轨迹；正在跑 1749084（easy 11 题 ×6，带文件清单报错）确认报错改进能否把公开通过率拉起来

### 3B vs 7B 对照（2026-12-14，同一 11 道 easy 题 ×6、temp 0.3 + `goal_suffix`）

| 模型 | 成功 | 公开通过 | tool_call_accuracy | 平均步数 | 调用/题 | 落盘轨迹 | 零调用轨迹 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3B base（1749084） | **4/66 = 6.1%** | 4/66 | 0.745 | 4.9 | 4.3 | 13/66 | 未计 |
| 3B base（1749502，重采） | **2/66 = 3.0%** | 2/66 | 0.649 | 5.1 | 5.3 | 25/66 | 15/66 |
| 7B base（1750643） | **1/66 = 1.5%** | 1/66 | 0.715 | 4.3 | 5.3 | 19/66 | 24/66 |

- **7B 不解决问题**：7B 的成功率（1.5%）不高于 3B（3–6%），`edit_file` 覆盖也只有 19/66，零调用 24/66。说明瓶颈不是参数量，而是「不落盘」这一行为没被触发 + 生成题隐藏测试偏严
- 7B 权重在 `/scratch/songsifan/hf`（家目录 50G 配额满，HF 缓存已迁到 scratch；清 7G pip 缓存后才恢复写入）
- 由此定案：**拒绝采样 SFT（RFT）在 3B/7B 上都不可行**，转 GRPO 单步修复（奖励=公开测试通过比例，不依赖成功样本）

### GRPO 落地（2026-12-14）

| 项 | 内容 | 证据 |
| --- | --- | --- |
| 实现 | [vare/train/grpo.py](vare/train/grpo.py)：任务→(描述 + 缺陷文件全文) 提示，模型输出整份修复文件，`score_code` 在临时工作区跑公开测试，奖励=通过比例；CLI `vare grpo`，脚本 `scripts/train_grpo.pbs` | `tests/test_grpo.py` 6 项（提取代码块、任务加载、打分、奖励列映射、batch 夹取） |
| 踩坑 1 | `vare_train` 缺 `httpx` → 作业秒挂（已装 0.29.0） | 1749545 exit=1 |
| 踩坑 2 | `num_generations`/batch 超过数据集行数时 TRL 丢掉整批、训练 **0 步**；已加 `clamp_batching`（batch 不超过行数、能被 num_generations 整除） | 1749545/1750642 均 `steps 0`，`test_clamp_batching_never_exceeds_rows` |
| 冒烟 | 3B、8 题、2 步（作业 1750814）：训练正常结束、adapter 落盘，但 `frac_reward_zero_std=1`（两条 completion 同分 0） | `adapters/qwen25-coder-3b-grpo` 首版 |
| 正式训练 | 作业 1750816：3B、41 题、`num_generations=8`、batch 8、**40 步**、lr 1e-5、24 分钟，adapter 47M 已保存 | 日志 `vare_grpo.o1750816` |
| **训练结果（负向）** | 奖励均值 **0.0497**（0.05 是「能编译」兜底分），最大 0.05，组内 std 均值 0.0013，**95% 的步组内零方差** → 梯度几乎恒 0；loss≈-0.0013、KL 3e-5，说明只有极少数 completion 拿到过公开测试分 | 奖励序列由 `~/reward_series.py` 从日志提取 |
| 结论 | GRPO 的瓶颈是**基座在单步修复上公开测试通过率≈0**，奖励退化成一个常数（编译兜底），不是超参问题。要么把任务再简化到「单断言、单行修改」，要么换更强基座；当前 3B/7B 都不满足 | 待补：`step-eval` base vs GRPO 的公开测试 pass@1 对照 |
| 补充指标 | `vare step-eval` + `scripts/eval_step.pbs`：单步评测（一次输出整份文件、按公开测试通过率打分），与多轮 Agent 评测解耦 | `vare/eval/step.py`、`tests/test_grpo.py` 6 项 |
| 未完成 | base / GRPO 的 step-eval 对照（1750843/1750844）跑成空报告：`--tasks` 用 `;` 分隔但 CLI 只按 `,` 切分 → 0 题。已修为 `[,;]` 双分隔（提交见下），GPU 窗口内未及重跑 | 报告 `20261214-080557-step-base`、`20261214-080628-step-grpo` 均为 `runs 0`，作废 |

**产物与复现**：adapter 在集群 `~/vare2/adapters/qwen25-coder-3b-grpo`（47M）并已拉回本地 `adapters/`；训练日志 `~/vare2/vare_grpo.o1750816`；下一窗口重跑评测：`MODEL=Qwen/Qwen2.5-Coder-3B-Instruct ADAPTER=adapters/qwen25-coder-3b-grpo PORT=8062 TAG=step-grpo REPEAT=2 qsub scripts/eval_step.pbs`（`TASKS` 用逗号分隔）。





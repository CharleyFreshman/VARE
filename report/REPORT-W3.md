# VARE W3–W5 报告：后训练与可验证奖励

**范围**：SFT（P1-5/6）、DPO（P1-7）、on-policy 采样诊断（P1-8 前置）、GRPO（P1-8）
**结论一句话**：在 1.5B–7B 量级上，「离线教师轨迹 SFT」「同源 DPO」「拒绝采样 RFT」三条路线全部负向；GRPO 的奖励退化（恒定 0.05）查明是奖励子进程用了无 pytest 的解释器，修复后 3B 单步修复 pass@1 = 0.643，奖励具备可用方差。

所有数字来自 `experiments/*/report.json`、集群训练日志与 `STATUS.md` 的原始记录，未做二次修饰。

## 1. 评测口径

| 项 | 设置 |
| --- | --- |
| 任务集 | L1 校准集 24 题（30B 恒过、3B 非恒过）；AI 生成题 41 题（`benchmark/generated/`） |
| 策略 | `direct`，16 步预算、200k Token、600s 墙钟 |
| 指标 | 成功率、写文件题数、`tool_call_accuracy`、无效调用率、平均步数、调用/题 |
| 配对方式 | 同任务、同预算、同 harness，仅模型/adapter 不同 |

L2–L4 的 19 题对 3B 全员 0 分，无法区分模型；因此小模型后训练一律以 L1 为校准集。

W3 任务批次对 30B 的难度（各 1 次）：`029`–`038` 4/10 = 0.40（`experiments/20261208-230350-w3`）、`039`–`055` 2/17 = 0.118（`experiments/20261209-002513-w3`）；W2 的 18 题 14/18 = 0.778（见 [REPORT-W2.md](REPORT-W2.md)）。W3 新增题把成功率从 0.78 压到 0.12–0.40，但 3B 仍全部落空。

## 2. SFT

| 模型 | 数据 | 训练 | 成功 | 写文件 | 调用/题 |
| --- | --- | --- | --- | --- | --- |
| 1.5B base | — | — | 0/19（L2+L3） | 1/19 | 0.68 |
| 1.5B SFT（旧渲染） | 61 条 success | 3 epoch / 12 步 | 0/19（L2+L3） | 0/19 | 0.58 |
| 1.5B SFT（修复渲染） | 61 条 success | 3 epoch / 12 步 | 0/19（L2+L3） | 0/19 | 5.68 |
| 3B base | — | — | 0/19（L2+L3） | **19/19 diff=0** | 4.05 |
| 3B SFT（旧渲染） | 61 条 success | 10 epoch / 40 步 | 0/19（L2+L3） | 3/19 | 11.4 |
| 3B SFT（修复渲染） | 61 条 success | 10 epoch / 30 步 | 0/19（L2+L3） | 2/19 | 34.5 |
| 3B base（L1 校准） | — | — | **4/24** | 8/24 | 2.42 |
| 3B SFT（L1 校准） | 61 条 success | 10 epoch / 30 步 | **0/24** | 2/24 | 25.0 |
| 3B SFT（闭环过滤） | 22 条（≤12 步、含 edit+run_tests） | 10 epoch / 20 步 | **0/24** | 2/24 | 14.3 |

L2+L3 那 19 题对 3B 全 0，无法区分模型，之后统一改用 L1（24 题）作校准集。1.5B 修复渲染版关键指标：base 调用准确率 0.538 / 无效 0.462、SFT 0.556 / 0.444，工具调用从旧版 11 次/19 题升到 108 次，但 **SFT 19/19 题 diff=0**——学会「查一下→总结结束」，从不落盘。3B 修复渲染版反而更差：调用准确率 0.453、无效 0.547、34.5 调用/题、23.4k Token/题。

失败机理：训练轨迹来自 30B 教师的长多轮交互，学生学走的是「反复调用工具」而不是「小改动一次落盘」；3B base 能解的 4 题（002/006/010/011）在 SFT 后全部丢失，且这 4 题 SFT 一次都没写文件。闭环过滤把训练集从 1196 条压到 137 条（success 51 → 过滤后 22），仍 0/24，in-sample 的 task_006/010 也不落盘 → **数据过滤不能解决 SFT 的负向**。

## 3. DPO

| 模型 | 偏好对 | 训练 | L1 成功 | 写文件 | 调用/题 |
| --- | --- | --- | --- | --- | --- |
| 3B（DPO 自己的 base） | — | — | 3/24 | 4/24 | 2.54 |
| 3B DPO | 45 对 / 9 任务 | 2 epoch / 12 步，loss 0.3959 | **1/24** | 1/24 | 18.8 |

L2+L3 同 19 题（作业 1744921）：DPO 0/19、**0/19 写文件**、7.00 步、21.8 调用/题、23.9k Token/题、6 题撞 `max_steps`；自己的 base 0/19、3/19 写文件、2.74 步、3.84 调用/题。

偏好对确实被学到（`rewards/accuracies` 0.625–0.875、`margins` 2.1–4.1），但 chosen 是 30B 长轨迹，学生只学到「多轮不停」：DPO 丢掉了 base 能解的 007 与 022，022 用 61 次调用仍 diff=0。偏好数据自身也偏小：784 样本 / 36 任务里只有 9 个训练任务同时有成功与失败轨迹，45 对全部是离策略（chosen 出自 30B 教师）。

## 4. on-policy 采样诊断（拒绝采样 RFT 前置）

| 批次 | 设置 | 成功 |
| --- | --- | --- |
| 30 题 ×4，temp 0.8，无后缀 | 0/120，62% 轨迹零工具调用（直接贴代码） |
| 30 题 ×1，temp 0 | 1/30 |
| 6 题 ×4，temp 0.3 + `goal_suffix` | 2/24，调用 1.37→4.71/题，无效 0.44→0.16 |
| 30 题 ×6，temp 0.3 + 后缀 | 5/180（2.8%），集中在 3 题 |
| 11 道 easy 题 ×6 ×3 批 | 0/66、4/66、2/66 |
| 7B，同一 11 道 easy 题 ×6 | **1/66（1.5%）** |

两个 harness 级修复有可测收益：`goal_suffix` 把调用量从 1.37 提到 5.26 次/题；「文件不存在」报错附带工作区文件清单后，easy 题从 0/66 升到 4/66。7B 不解决问题（1.5% < 3B 的 3–6%），说明瓶颈是「不落盘」这一行为，而不是参数量。累计成功轨迹约 13 条，不足 RFT 所需的 15–20 条。

## 5. GRPO

形态：单步修复。输入 = 任务描述 + 缺陷文件全文；输出 = 修复后的整份文件；奖励 = 临时工作区里公开测试通过比例（全过 1.0，解析不出代码块 0，其余 0.05 + 0.95 × 通过比例）。

| 作业 | 设置 | 结果 |
| --- | --- | --- |
| 1750814 | 3B、8 题、2 步 | 跑通、adapter 落盘，但组内奖励零方差 |
| 1750816 | 3B、41 题、8 采样、40 步 / 24 分钟 | 奖励均值 **0.0497**、最大 0.05、组内 std 均值 0.0013、**95% 的步零方差** |
| 1752093 | 3B、14 题单步校准集、base 评测 → 20 步 GRPO → adapter 评测 | 三段产物一致：pass 0/28、奖励恒 0.05（160/160）、`frac_reward_zero_std=1`、loss 0、grad_norm 0 |

### 5.1 复核：奖励退化是评测实现缺陷，不是模型问题

1752093 的 `text_head` 显示模型输出的是**正确修复**（如 `chunk_list` 的 `range(0, len(xs), n)`，公开测试可通过），却仍记 0.05。定位到 [vare/train/grpo.py](vare/train/grpo.py) 的 `score_code`：子进程硬编码 `"python"`，而计算节点 `/usr/bin/python` 没有 pytest（`python -m pytest` → `No module named pytest`），测试从未执行，所有 completion 都落到「能编译」保底分 0.05，`compile()` 在同环境自然全过。

| 项 | 修复 |
| --- | --- |
| 解释器 | 子进程改用 `sys.executable`，与训练/评测同一 venv |
| 环境探针 | 新增 `ensure_pytest()`，训练与 `step-eval` 开始前跑 `pytest --version`，缺失直接报错，不静默退化成常数奖励 |
| 可诊断性 | `score_code(diag=...)` 回填 `rc / passed / failed / tail`，写入 `reward_rows.jsonl` 与 `step-eval` 的 `outcomes` |
| 计分 | 有测试计数时 `0.05 + 0.95 × 通过比例`（全挂仍 0.05 保方差，全过 1.0）；无计数（pytest 没跑起来）返回 0.0 |

`ensure_pytest()` 在 1753479 上按设计拦住训练：训练 venv `~/vare_train` 没装 pytest，作业在 GRPO 前直接报 `RuntimeError`，不再静默产出常数奖励。补装 pytest 9.2.0 后重提 1753496。

集群实测：正确实现 1.0、原始缺陷代码 0.05（`rc=1`、`passed=0`、`failed=1`）。测试覆盖 `test_score_code_uses_current_interpreter`、`test_score_code_runs_real_tests`、`test_score_code_without_pytest_output_returns_zero`。

**因此 1750816 的「奖励退化」结论作废**：那次 40 步同样跑在缺 pytest 的解释器上，奖励恒为保底分与模型能力无关。

### 5.2 修复后的 base 真实分数（作业 1753468）

3B base、14 题单步集、`scripts/step_eval.pbs`（A40，单次运行）：

| 指标 | 值 |
| --- | --- |
| pass@1（单次 14 题） | **9/14 = 0.643** |
| pass@1（重复 2 次，28 次） | **21/28 = 0.750** |
| mean_score | 0.661 / 0.7625 |
| code_rate | 1.0 |
| tokens | 1780 / 3568（≈127/题） |
| wall_s | 19.6 / 39.6 |

逐题：9 题一次改对得 1.0；5 题测试全挂得 0.05（`rc=1`、`passed=0`、`failed=1`）——`clamp_upper`、`first_index`、`is_even`（把 `x % 2 == 0` 改成 `!= 0`，逻辑反了）、`parse_bool`（只认小写 `true`）、`safe_div`。所有行的 `pytest_rc` 都是 0 或 1，确认测试真实执行。

同一条流水线在修复前给出 0/14 且恒 0.05，修复后 9/14：**3B 的单步修复能力真实存在（≈0.64），此前「基座几乎从不通过公开测试」是解释器错误造成的观测偏差**。奖励分层（0.05 与 1.0 混合、组内可见方差）满足 GRPO 的前提，重训作业 1753479 据此提交。

### 5.3 修复奖励后的 GRPO 重训（作业 1753496）

| 阶段 | 设置 | 结果 |
| --- | --- | --- |
| base 评测（`184926-step-base`） | 14 题 × 2 | pass 19/28 = 0.679、mean_score 0.695 |
| GRPO 训练 | 20 步、8 采样、160 条 completion | 奖励 95×1.0 / 65×0.05，均值 0.614；组内 8/14 有方差，平均组内 std 0.182 |
| adapter 评测（`185228-step-grpo`） | 同 14 题 × 2 | pass 20/28 = 0.714、mean_score 0.729 |
| 配对复核（`185436-step-base4` / `185438-step-grpo4`） | 同 14 题 × 4（各 56 次） | base 38/56 = 0.679、GRPO 40/56 = 0.714 |

- 奖励不再被常数支配：除 0.05 与 1.0 两端外还有 0.1688 / 0.6437 / 0.7625 / 0.8813 的中间值，部分通过真实发生；20 步里 9 步 `frac_reward_zero_std=0`，另 11 步八条采样同对或同错，属小样本正常现象。
- 逐题配对（56 次均值）：唯一一致变化是 `step_is_even` 从 **0.53 → 1.00**（base 的采样里一半仍写成 `x % 2 != 0`），其余 13 题完全相同。
- 总差异 +0.036（38/56 → 40/56）落在 95% 置信区间内，且这 14 题同时是训练集与评测集（in-sample），**不能声称泛化增益**。
- 与旧的「奖励退化」范式对照：同一套 20 步训练，旧奖励下 loss/grad_norm 恒 0、adapter 与 base 逐条同分；新奖励下梯度真实出现、`is_even` 这类单题被稳定学会，说明先前把「训练无效」归因于模型能力是错的。
- 瓶颈转移：14 题里 4 题（`first_index` / `normalize_space` / `parse_bool` / `safe_div`）base 与 GRPO 都是 0.05，八次采样全错，属于「连提示都读不懂」或「隐藏边界未覆盖」，扩 GRPO 步数不会有帮助；要提升得先加同类题或补 few-shot。

### 5.4 留出集验证：增益不可迁移（作业 1753788 / 1753789）

为排除 in-sample 干扰，另建 14 道同粒度留出题（`benchmark/generated/step_holdout`，函数名与模板族同训练集无交集：词序反转、去重保序、区间合并、JSONL 空行、指数退避、百分比变化、分组、字节截断、邮箱校验、累加、缺失数、单层展平、滑动平均、连字符）。生成器 `python scripts/make_step_set.py --set holdout` 自检 14/14（残缺 0.05、参考解 1.0），`tests/test_step_eval.py::test_holdout_set_is_disjoint_from_train_set` 守住两套题名不重叠。

| 组 | 设置 | pass@1 | mean_score | 耗时 |
| --- | --- | --- | --- | --- |
| base（`201536-step-holdout-base`） | 14 题 × 5 = 70 次 | **52/70 = 0.743** | 0.756 | 113s |
| GRPO 20 步（`201807-step-holdout-grpo2`） | 同任务同预算 | **49/70 = 0.700** | 0.715 | 143s |

逐题差值（5 次通过率）：

| 题 | base | GRPO | 差 |
| --- | --- | --- | --- |
| `valid_email` | 0.80 | 1.00 | +0.20 |
| `flatten_once` | 1.00 | 0.80 | −0.20 |
| `read_jsonl` | 0.20 | 0.00 | −0.20 |
| `retry_delay` | 0.80 | 0.40 | −0.40 |
| 其余 10 题 | — | — | 0 |

- 总差 **−0.043**，70 次采样的二项 95% 区间约 ±0.09，方向为负且不显著：留出集上 GRPO 无提升。
- 与训练集结论（§5.3，`is_even` 0.53→1.00、总 +0.036）合并看：20 步 GRPO 学到的是**具体题目的具体修法**，不是可迁移的修复模式。`retry_delay`（`base ** attempt` vs `base * attempt`）和 `flatten_once`（`extend` 非列表元素）都被训练扰动搞坏，说明小步数 LoRA 在改变分布的同时损失了基座的通用单行修复直觉。
- 两题恒 0（`percent_change` 分母取新值、`reverse_words` 按字符反转）在 base 与 GRPO 的 10 次采样里全错，属题意理解而非训练问题；`read_jsonl` 的 base 也只有 0.20，题面「空行导致解析崩溃」提示偏弱。
- 留出集 base 0.743 高于训练集 base 0.679，说明留出题整体更容易，两套题不严格同分布——这只会让「无提升」的结论更保守成立。

### 5.5 恒错题归因：题面缺验收契约，不是代码生成能力

两套单步集共 6 道「10 次采样全错」的题（训练集 4 道、留出集 2 道），从 `outcomes.text_head` 逐条看模型实际输出：

| 题 | 题面 | 模型输出 | 归因 |
| --- | --- | --- | --- |
| `first_index` | 下标偏移 | 保留 `xs.index(x) + 1`，只加了 `try/except` 返回 -1 | 规格理解：把「偏移」读成「异常处理」 |
| `normalize_space` | 压缩空白写成删除空格 | `''.join(s.split())`，把所有空白删光 | 规格理解：不知道「压缩」= 保留单个空格 |
| `parse_bool` | 布尔解析只认 true | 加 `'false'` 分支并 raise，仍不认 `'1'`/`'yes'` | 规格理解：不知道要支持的值域 |
| `safe_div` | 除零未处理 | 抛 `ValueError`，而测试期望返回 `0.0` | 规格理解：不知道返回值契约 |
| `percent_change` | 百分比变化用新值做分母 | 保留 `/new`，只加 `new == 0` 保护 | 规格理解：没读到「分母」信息 |
| `reverse_words` | 按字符反转而不是按词反转 | 每个词内部反转字符 | 题面歧义：两种解释都自洽 |

- 6/6 都是**模型给出了自洽但与测试不一致的实现**，不是语法错误或能力缺失；`code_rate` 恒为 1.0，输出全部是合法 Python。
- 根因是题面只描述缺陷位置，没给输入/输出契约（期望返回值、要支持的值域、边界行为）。隐藏测试的期望只存在于评测侧，模型只能猜。
- 对 GRPO 的直接含义：这 6 题奖励恒 0.05，属于「无论怎么采样都拿不到梯度」的死题，扩步数、加采样都无效；要提分必须先改题面。
- 反向证据：`step_is_even`（题面同样只写「奇偶判断取反」）能被 20 步 GRPO 从 0.53 推到 1.00，说明「现象描述 + 单行语义」这类题面是可学的；上述 6 题缺的是可枚举的验收契约。
- 已补契约（2026-12-21）：6 道题面改为写明输入/输出/边界契约（如 `safe_div` b=0 返回 `0.0` 不抛异常、`first_index` 返回 0-based 下标、`percent_change` 以 `old` 为分母），`scripts/make_step_set.py` 重新生成两套题并自检 14/14，`tests/test_step_eval.py::test_six_contract_tasks_have_explicit_contract` 守回归。重评已于 2026-12-21 执行（§5.9）：6 题里 5 题从 0.05 升到 1.00，`reverse_words` 只到 0.24。§5.3–§5.8 的数字仍是改题前口径。

### 5.6 步数消融：0 / 20 / 40 步，越多越偏

| 步数 | 训练集 pass | 留出集 pass | 训练奖励（320/160 行） |
| --- | --- | --- | --- |
| 0（base） | 38/56 = 0.679 | 52/70 = 0.743 | — |
| 20（`…-grpo-step2`） | 40/56 = 0.714 | 49/70 = 0.700 | 95×1.0 + 65×0.05，均值 0.614 |
| 40（`…-grpo-step40`，作业 1753946/1753947） | 19/28 = 0.679 | **48/70 = 0.686** | 216×1.0 + 104×0.05，均值 0.725 |

- 口径：训练集 base/20 步为 REPEAT=4（56 次），40 步为 REPEAT=2（28 次）；留出集三组均 REPEAT=5（70 次）。
- 40 步的奖励分布明显更「满」（1.0 占比 67.5% vs 20 步的 59.4%），训练集却回落到 base 水平，留出集继续下降——**训练集得分与留出集得分在 20 步后分叉**。
- 留出集逐题（对照本地三份报告）：40 步把 `truncate_bytes` 从 base/20 步的 3/5 打到 0/5、`valid_email` 从 20 步的 5/5 降到 3/5（base 4/5），`retry_delay` 从 20 步的 2/5 回到 base 的 4/5；相对 base 净变化为 `truncate_bytes` −3/5、`valid_email` −1/5，其余 12 题不变。同一组参数在不同题上一升一降，是分布漂移而不是能力增长。
- 结论：**不是步数不足**。20 步的 +0.036 是训练题过拟合的峰值，继续训练同时损失训练集与留出集，梯度信号被「能编译保底 0.05 + 少量真通过」的稀疏奖励主导。
- 仍然恒错的两组（训练集 `first_index`/`parse_bool`/`safe_div`，留出集 `percent_change`/`reverse_words`）在任何步数下都是 0.05，与 §5.5 的题面归因一致。

Wilson 95% 置信区间（`z=1.96`，与 §5.3–5.6 同源计数）：

| 组 | 训练集 | 留出集 |
| --- | --- | --- |
| base | 0.679 [0.548, 0.786] | 0.743 [0.630, 0.831] |
| GRPO 20 步 | 0.714 [0.585, 0.816] | 0.700 [0.585, 0.795] |
| GRPO 40 步 | 0.679 [0.493, 0.821] | 0.686 [0.570, 0.782] |

三组区间全部重叠，训练集与留出集的差（+0.036 / −0.043）都落在单个区间宽度内；能成立的是方向与逐题结构（训练题 `is_even` 翻倍、留出集 3 题下降），不是「显著提升」。

### 5.7 失败轨迹级案例：4 条完整轨迹

`logs/` 本地保留 77 条轨迹，覆盖 W1–W3 直接执行、pilot 与 recovery 回归。下面 4 条覆盖四种失败机制；模型均为 `nvidia/nemotron-3.5-lightning-30b-a3b`（temperature 0，max_steps 24，token 300k，墙钟 900s），结果取自对应 `experiments/*/report.json`。

| # | run_id | 任务 | 步/调用/无效 | 落盘 | 终态 | 失败机制 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `task_031-20261208-225621-2502` | `task_031`（L3） | 3/2/0 | 0 次编辑，diff 0 | public 0/1、hidden 2/15，`success=false` | **读完即停**：search → read 后第 3 步 assistant 空内容、无工具调用，`stop=completed` |
| 2 | `task_021-20261210-085111-2f4f`（第 1 轮） | `task_021`（L2） | 9/8/0 | 0 次编辑，diff 0 | verifier 第 2 轮后 `success=true`（总 24 步 / 2 轮，hidden 6/6） | **计划不落盘**：终答列出 3 项修法，但从未调用 `edit_file`；回灌公开测试失败摘要后第 2 轮才落盘（3 次编辑） |
| 3 | `task_038-20261208-230141-3047` | `task_038`（L4） | 16/17/4 | 7 次 `edit_file` 中 3 次成功 | public 0/1、hidden 7/9，`success=false` | **编辑失败循环**：`old_string` 不匹配 ×2、缺 `new_string` ×2；3 次落盘后公开测试仍挂，读完测试文件后空回复结束 |
| 4 | `task_056-20261211-184121-e7d2` | `task_056`（L4） | 13/12/0 | 2 次（`parsing.py`、`judge.py`） | public 1.00、hidden 5/6，`success=false` | **公开测试盲区 + 过早宣布完成**：终答明确判定 `bm25.py`「无需改动」，隐藏测试仍挂 1 条（IDF 缺 `1+` 平滑） |

逐条机制：

1. **`task_031` 读完即停**：第 1 步 `search_files("def evaluate_predictions")`，第 2 步 `read_file("evaluate.py")`，第 3 步 assistant 返回空内容且 `tool_calls=[]`，循环以 `completed` 结束。整条轨迹 6,952 Token / 27.3s，`changed_files=[]`。模型已经读到指标计算错误（`sec = g["review_id"] == p["review_id"]` 等），但没有产生「先改一行再跑测试」的动作，说明停止条件只看「模型是否还有话说」，不看「是否已落盘」。
2. **`task_021` 计划不落盘（verifier 可修复）**：第 1 轮 9 步全是 search/read，终答写「Summary of required changes: 1. parse_rows … 2. validate … 3. writer …」，但 0 次 `edit_file`。同一 run_id 进入 verifier 第 2 轮后，公开测试失败摘要回灌，模型 3 次编辑 `parser.py` / `validator.py` / `writer.py`，最终 hidden 6/6 通过（`rounds=2`，`stop_reason=max_steps`）。这条轨迹说明「不落盘」不是不会改，而是缺少「必须落盘并验证」的反馈；也是 W2 verifier 相对 direct 提升的微观证据。
3. **`task_038` 编辑失败循环**：模型 7 次调用 `edit_file`，其中 2 次 `old_string` 未在文件中找到、2 次缺少必填 `new_string`（被 harness 记为无效调用，`invalid_tool_calls=4`）；3 次成功后 `run_tests` 仍返回 `exit_code=1`（`F..`）。第 14–15 步重新 search/read 测试文件，第 16 步空回复结束，`public_passed=0`、`hidden_passed=7/9`。机制是「工具参数错误消耗预算 + 看到失败后未形成下一次修复」。
4. **`task_056` 公开测试盲区**：模型用 13 步读完 5 个模块与公开测试，修好 `parsing.py`（`paras[i+1]` → `paras[i]`）与 `judge.py`（否定极性双向比较），`run_tests` 退出码 0 后宣布「修复完成，所有 test_pipeline.py 测试通过」。终答里明确写 `bm25.py`「IDF 可能因段落错位导致计算错误（已随 parsing 修复自行纠正）— 无需改动」，但隐藏测试检查高频词 IDF 必须为正（`log(1 + …)` 平滑），`hidden_passed=5/6`。机制是模型把「公开测试全过」当成「任务完成」，并用事后解释替代了对 `bm25.py` 的验证。

补充（行为缺陷而非失败）：`task_042-20261212-214617-4370-r2`（recovery 第 2 轮）第 3 步一次编辑成功、公开测试退出码 0 后，从第 4 步到第 20 步连续 16 次 `run_tests` 全部 `exit_code=0`，第 21 步才 `search_files`，撞 `max_steps` 结束；最终 hidden 7/7 通过，但轮内重复动作浪费了 15 步预算。现有「无进展终止」只比较相邻两轮公开测试结果，覆盖不到轮内重复。

### 5.8 GRPO 泛化失败的结构分析：可迁移修复模式、数据多样性与模型能力

口径：本地 `experiments/20261214-185436-step-base4`（训练 base 56 次）、`20261215-050552-step-grpo`（训练 40 步 28 次）、`20261214-201536-step-holdout-base`、`20261214-201807-step-holdout-grpo2`、`20261215-050720-step-holdout-grpo40`（留出各 70 次）；训练 20 步逐题来自 §5.3 的 56 次配对（该报告未拷回本地，只保留汇总）。

留出集逐题（5 次通过率）：

| 题 | base | GRPO 20 步 | GRPO 40 步 | 观察 |
| --- | --- | --- | --- | --- |
| `cumsum` / `dedupe` / `group_by_key` / `merge_intervals` / `missing_number` / `moving_average` / `slugify` | 1.00 | 1.00 | 1.00 | 7 题全程稳定 |
| `flatten_once` | 1.00 | 0.80 | 1.00 | 20 步扰动，40 步恢复 |
| `read_jsonl` | 0.20 | 0.00 | 0.20 | base 本就低分，20 步归零 |
| `retry_delay` | 0.80 | 0.40 | 0.80 | 20 步下降，40 步恢复 |
| `truncate_bytes` | 0.60 | 0.60 | 0.00 | 40 步归零（相对 base −3/5） |
| `valid_email` | 0.80 | 1.00 | 0.60 | 20 步 +1/5，40 步 −1/5 |
| `percent_change` | 0.00 | 0.00 | 0.00 | 恒错：题面缺分母契约（§5.5） |
| `reverse_words` | 0.00 | 0.00 | 0.00 | 恒错：题面两种解释都自洽（§5.5） |
| **合计** | **52/70 = 0.743** | **49/70 = 0.700** | **48/70 = 0.686** | 增益不可迁移 |

训练集逐题：base 9 题稳定 1.00、`is_even` 0.50（2/4）、4 题恒 0.05（`first_index` / `normalize_space` / `parse_bool` / `safe_div`）；20 步后只有 `is_even` 从 0.53 升到 1.00，其余 13 题不变；40 步 `is_even` 回落到 0.50，其余不变（19/28 = 0.679）。

三条解释，按证据强度排序：

1. **只有「近边界 + 契约明确 + 单点语义翻转」的题能拿到梯度**。`is_even` 是训练集里唯一同时满足三点的题：base 通过率 0.53（8 条采样里一半写成 `x % 2 != 0`，组内有方差）、题面直接写「奇偶判断取反」、修法是单个比较符翻转。20 步 GRPO 正是把它推到 1.00。反例是 4 道恒错题：base 与 GRPO 的 8 条采样全错，奖励恒 0.05，没有组内方差；`first_index` / `parse_bool` / `safe_div` / `normalize_space` 的 `reward_rows.jsonl` 均值仅 0.05–0.17，训练再久也不产生梯度。
2. **数据多样性不足：14 题 = 14 个不同修法，每族只有 1 题**。GRPO 无法对「同一修法」做平均，只能记住单题的具体 token 序列；留出集里没有与 `is_even` 同族的题，所以 20 步学到的「这一题怎么改」无法迁移。训练采样奖励（`reward_rows.jsonl`，step2 160 行 / step40 320 行）全部落在 0.05 与 1.0 两端：step2 为 95/65，step40 为 216/104（1.0 占比 59.4% → 67.5%）。奖励越训越「满」，但留出集没有同族题可承接，反而因分布漂移丢分（`truncate_bytes` 3/5→0/5、`valid_email` 5/5→3/5）。
3. **模型能力限制不在单点代码生成，而在契约理解与行为链**。3B base 在单步上已能稳定解 9/14 训练题与 8/14 留出题（0.68–0.74），剩余错误集中在题面缺契约（6 题，§5.5）与边界处理（`read_jsonl` 空行、`truncate_bytes` 多字节、`valid_email` 域名规则）；这些不是 8 条采样能补的「语义选择」问题。多轮 Agent 上 3B 仍反复出现不落盘（§5.7），说明瓶颈在「读到 → 落盘 → 验证」的行为链，单步 pass@1 与多轮成功率之间没有观察到传导。

结论：GRPO 的负向结果不是训练步数不足，而是「可验证奖励」只覆盖了单题通过与否，未覆盖可迁移性；0/20/40 步已足以支撑该结论，不再加步数。下一步若要验证多样性假设，应把训练集扩成每族 ≥3 题（例如 5 族 × 3 题）再跑同样 20 步，而不是继续调步数。

### 5.9 改题后重评：恒错题消失，但天花板抹平了区分度（作业 1799208–1799213）

`scripts/make_step_set.py` 补完 6 道题的验收契约后（§5.5），2026-12-21 在 Vanda GN-A40-004 复跑 base / GRPO-20 步 / GRPO-40 步 × 训练集/留出集共 6 组：每组 14 题 × REPEAT=5 = 70 次，`adapter` 分别为 none / `qwen25-coder-3b-grpo-step2` / `qwen25-coder-3b-grpo-step40`，6 个作业 `rc=0`，单作业 87–147s。

| 集合 | 组 | 改题前 | 改题后 | Wilson 95% |
| --- | --- | --- | --- | --- |
| 训练集(14) | base | 38/56 = 0.679 | **69/70 = 0.986** | [0.923, 0.997] |
| 训练集(14) | GRPO 20 步 | 40/56 = 0.714 | 68/70 = 0.971 | [0.902, 0.992] |
| 训练集(14) | GRPO 40 步 | 19/28 = 0.679 | 68/70 = 0.971 | [0.902, 0.992] |
| 留出集(14) | base | 52/70 = 0.743 | **55/70 = 0.786** | [0.676, 0.866] |
| 留出集(14) | GRPO 20 步 | 49/70 = 0.700 | 55/70 = 0.786 | [0.676, 0.866] |
| 留出集(14) | GRPO 40 步 | 48/70 = 0.686 | 54/70 = 0.771 | [0.660, 0.854] |

改题前训练集为 REPEAT=4（56 次）与 REPEAT=2（28 次）两种口径，改题后一律 70 次；留出集前后都是 70 次。

改前 6 道恒错题（5 次通过率）：

| 题 | 改前 base | 改后 base | 改后 GRPO 20 | 改后 GRPO 40 |
| --- | --- | --- | --- | --- |
| `first_index` | 0.05 | **1.00** | 1.00 | 1.00 |
| `normalize_space` | 0.05 | **1.00** | 1.00 | 1.00 |
| `parse_bool` | 0.05 | **1.00** | 1.00 | 1.00 |
| `safe_div` | 0.05 | **1.00** | 1.00 | 1.00 |
| `percent_change`（留出） | 0.05 | **1.00** | 1.00 | 1.00 |
| `reverse_words`（留出） | 0.05 | **0.24** | 0.24 | 0.24 |

改后仍有方差的题：训练集只剩 `is_even`（base 0.81 / GRPO 0.62 / 0.62），其余 13 题三组恒 1.00；留出集 `flatten_once` 0.81/1.00/1.00、`read_jsonl` 0.24/0.43/0.05、`retry_delay` 0.62/0.62/1.00、`reverse_words` 0.24/0.24/0.24、`slugify` 0.81/1.00/1.00、`truncate_bytes` 0.62/0.24/0.24、`valid_email` 0.81/0.62/0.43，其余 7 题恒 1.00。

四条结论：

1. **P2-15 验收达成**：4 道训练集恒错题全部 0.05 → 1.00，留出集 `percent_change` 同样 0.05 → 1.00，同模型、同采样预算、唯一变量是题面。§5.5 的归因（缺输入/输出/边界契约，不是代码生成能力不足）被直接证实。
2. **`reverse_words` 是唯一没被契约救回的题（0.24）**：写明「按词反转、单词内部顺序不变、空串返回空串」后仍有 4/5 采样写成字符反转。它不是缺契约，而是 3B 对「reverse words」的先验过强；也说明补契约只能消除规格歧义，不能消除错误先验。
3. **天花板效应抹平了 GRPO 的全部信号**：训练集 13/14 题恒 1.00，唯一有方差的 `is_even` 上 base 0.81 反而高于 GRPO 的 0.62；留出集 base 与 GRPO-20 同为 55/70（区间完全重合），GRPO-40 54/70。改题前 20 步在训练集上的 +0.036 增益随题面补全一起消失——不是 GRPO 变差，而是题目难度掉到 base 已饱和的位置，没有可学空间。
4. **20 步与 40 步在改后完全同分**（68/70、逐题通过数一致），再次确认步数不是瓶颈；留出集三组在各题上互有升降（20 步 `truncate_bytes` 0.62→0.24、`valid_email` 0.81→0.62，40 步 `retry_delay` 0.62→1.00），是采样漂移而非能力差异，与 §5.8 的结论一致。

对 P2-16 的直接含义：方向 1（题面完整性）已验证，但它把「恒错题」变成了「恒对题」；**必须先做方向 2（每族 ≥3 题 + 难度上探）再谈方向 3（奖励形状）**，否则任何 GRPO 重训都只是在 0.97 / 0.79 的饱和面上采样。

### 5.10 族内扩容与难度分档：15 题校准（作业 1799903）

§5.9 的结论是「题被打穿」，因此按 P2-16 方向 2 重建训练集：族按可迁移修法划分（F1 边界差一 / F2 空值缺省 / F3 返回契约 / F4 文本规范化 / F5 聚合结构），档按「改几处 + 几条契约」划分（D1 单行单点 / D2 2–3 行 + 1 个边界 / D3 ≥3 个语义点），15 题 = 5 族 × 3 档。同时新增同族留出 5 题（与训练集同族不同函数）、保留跨族留出 14 题、旧 7 题移入 `step_legacy`。生成器自检：`train 15/15`、`holdout 14/14`、`holdout_same 5/5`、`legacy 7/7`，每题 `broken < 1.0` 且 `fixed = 1.0`。

基座校准（A40，15 题 × REPEAT=5 = 75 次，139s，`20261221-224404-step-calib15-base`）：

| 档 | mean_score | pass@1 | 落在 0.2–0.8 的题数 |
| --- | --- | --- | --- |
| D1（5 题） | 1.000 | 1.000 | 0/5 |
| D2（5 题） | 0.563 | 0.120 | 3/5 |
| D3（5 题） | 0.667 | 0.200 | 4/5 |
| **整体** | **0.744** | **0.440** | **7/10（D2+D3）** |

按族：F1 0.333、F2 0.533、F3 0.333、F4 0.333、F5 0.667。

读法：

1. **区分度已恢复**：整体 pass@1 从改题后的 0.986 回到 0.44，D2/D3 有 7/10 题落在 0.2–0.8，满足「GRPO 有组内方差」的前提（判据要求 D2/D3 各 ≥2 题，实际 3/5 与 4/5）。D1 按设计饱和，只作保底分层。
2. **多断言分层奖励生效**：mean 0.744 远高于 pass@1 0.44，实测出现了 0.05 / 0.37 / 0.53 / 0.68 / 0.76 / 0.87 / 1.00 七档得分，比改前「0.05 与 1.0 两端」的分布更适合做奖励形状实验。
3. **两题需要返修**：`snake_case`（D2）5 次全是 0.05——连「下划线 + 空格」的基础替换都没做对，属于该档里的死题；`merge_ranges`（D3）5/5 全过，是 D3 里唯一饱和题，需上难（乱序包含、空区间、单点区间）。整体 0.44 略低于 0.45 的下界，主因就是这两题（一死一满）与 D1 的满分拉偏，修掉后需再校准一次才进训练。
4. 工程坑：首次提交（1799704）在计算节点上撞到端口占用（`OSError: [Errno 98] Address already in use`）导致 `server 未就绪`、整批作废；`scripts/step_eval.pbs` 已加端口探测，被占用时自增重试。

返修后第二次校准（作业 1809582，`TAG=calib15-base2`，A40，134s）：`snake_case` 降到 D2（只做空格/连字符统一下划线，去掉驼峰拆分）后 mean 0.05 → **0.683**；`merge_ranges` 上难到 D3（返回 `{'merged': [...], 'total': 覆盖点数}` 双语义 + 包含关系断言）后 1.00 → **0.287**。整体 pass@1 0.40、mean 0.7414；D2 mean 0.715（4/5 题落在 0.2–0.8）、D3 mean 0.509（5/5 落在 0.2–0.8，pass@1 为 0）。

**判据修正**：均值落在 0.2–0.8 只说明「有可学空间」，不等于 GRPO 有梯度。逐次得分看，6 题 5 次采样完全同分（`merge_ranges` 0.2875×5、`paginate` 0.7625×5、`parse_bool` 0.6833×5、`snake_case` 0.6833×5、`stable_unique` 0.525×5、`summarize` 0.3667×5，std=0），只有 `clamp`（0.127）、`ellipsis_truncate`（0.155）、`get_or`（0.127）、`parse_amount`（0.095）4 题有组内方差。原因是对同一题模型在 temperature 0.3 下输出固定、恰好稳定通过固定条数断言。因此离线校准只能判定「无死题、无饱和」，组内方差必须在训练采样温度（temp 1.0）下再看一次，或直接进 GRPO 由训练采样放大。

温度复测（作业 1809945，`TAG=calib15-temp10`，`CFG=configs/local-gen-t1.yaml`，163.7s）：整体 pass@1 0.4133、mean 0.7319。**无方差的题从 6 道降到 1 道**——只剩 `ellipsis_truncate`（0.6833×5，std=0），其余 14 题 std 在 0.116–0.380：`merge_ranges` 0.277、`summarize` 0.253、`clamp` 0.237、`parse_amount` / `stable_unique` 0.190、`snake_case` / `parse_bool` 0.155、`get_or` 0.127、`paginate` 0.116，D1 的 `normalize_space` / `safe_div` 出现 0.05 偶发失败（std 0.380）。说明 temp 0.3 下「稳定过一半」是解码温度太低造成的假象，高温下同一题的断言通过条数开始波动，**GRPO 的组内梯度前提达成**。`ellipsis_truncate` 反向（temp 0.3 有方差、1.0 无）源于该题断言只有 1/3 与 2/3 两档、模型稳定落在 2/3，单题不构成阻塞。

### 5.11 扩容后重训：梯度前提已满足，20 步 GRPO 仍无迁移增益（作业 1810267 / 1810391–1810393 / 1810546）

口径：训练集用 §5.10 的 15 题（5 族 × 3 档），**`DATA` 必须显式传 `benchmark/generated/step`**——`train_grpo.pbs` 默认 `benchmark/generated`，而 `load_step_tasks` 读 `<DATA>/tasks`，不覆盖就会训练旧的 30 道生成题。20 步、`num_generations 8`、`batch 8`、`grad_accum 2`、`lr 1e-5`、`temperature 0.9`、`beta 0.04`，2 分 35 秒、160 条 completion、`exit=0`。

训练侧奖励：`reward_mean 0.7536`、`test_pass_rate 0.9625`，分布为 1.0×78 / 0.7625×12 / 0.6833×25 / 0.525×15 / 0.3667×16 / 0.2875×8 —— **6 档分层**，且多数步 `frac_reward_zero_std=0`，说明组内方差在训练采样温度下成立（§5.10 的 temp 1.0 结论被训练侧复现）。

三组评测（REPEAT=5，base 训练集与同族留出取自 §5.10 `calib15-base2` / `base-same`，跨族 base 取 §5.9 `holdout-base-fix`，同题同重复）：

| 组 | base | GRPO 20 步 | Δ |
| --- | --- | --- | --- |
| 训练集 15 题（75 次） | 0.400 / 0.7414 | 0.413 / 0.7435 | +0.013 |
| 同族留出 5 题（25 次） | 0.280 / 0.6327 | 0.240 / 0.6327 | −0.040 |
| 跨族留出 14 题（70 次） | 0.786 / 0.7964 | 0.757 / 0.7693 | −0.029 |

（pass@1 / mean_score。25 次采样的二项 95% 区间约 ±0.16，70 次约 ±0.09，三处变化都在噪声内，能成立的只有方向。）

1. **训练集只 +0.013**，远小于 §5.3 的 +0.036；同族与跨族留出同时为负。即使把题目扩成每族 3 题、难度上探到 D3、断言带来 6 档奖励，20 步 GRPO 依然没有学到可迁移的修法。
2. **这次不能再归因于数据侧**：训练侧奖励分层充分、`frac_reward_zero_std` 多数为 0、题面契约齐全、无死题无饱和（§5.10）。族内扩容修好了「有没有梯度」，没修好「梯度指向什么」。
3. 同族留出的 `mean_score` 与 base 完全相同（0.6327），差别只在整题全过次数（7 次 vs 6 次）——模型对同族题的断言通过条数没变，只是偶发全过的运气。
4. 因此 P2-16 只剩方向 3（奖励形状）可动：当前奖励是「本题断言通过比例」，梯度天然指向「把这一题多过一条断言」，而不是「这个修法」。下一步应改成按族归一/跨样本对比的奖励，或把 pass@k 权重引入，而不是继续加步数或加题量。

### 5.12 奖励消融：稠密与稀疏都不改变迁移能力（作业 1811364 + 三段评测）

为检验「稠密部分奖励是否让模型只学'多过一条断言'」（§5.11 结论 4），新增 `--reward-mode`：`dense` = 0.05 + 0.95 × 通过比例（历史口径），`sparse` = 断言全过才 1.0、否则 0。同数据（15 题）、同步数（20）、同采样（8 路）、同 lr/batch，只换奖励。sparse 训练 `exit=0`、`reward_dist {0.0: 84, 1.0: 76}`（奖励确实只剩两端）、`reward_mean 0.475`。GRPO 的产物是 `reward_rows.jsonl` + 作业日志 summary，不写 `train_meta.json`（那是 SFT 口径）。

四组对照（REPEAT=5；sparse 跑了两次独立训练，用来估计训练间波动）：

| 组 | base | dense | sparse #1 | sparse #2 |
| --- | --- | --- | --- | --- |
| 训练集 15（75 次） | 0.400 / 0.7414 | 0.413 / 0.7435 | 0.400 / 0.7372 | 0.400 / 0.7361 |
| 同族留出 5（25 次） | 0.280 / 0.6327 | 0.240 / 0.6327 | 0.320 / 0.6327 | 0.240 / 0.6073 |
| 跨族留出 14（70 次） | 0.786 / 0.7964 | 0.757 / 0.7693 | 0.771 / 0.7829 | 0.800 / 0.8100 |

1. **奖励形状不是瓶颈**：sparse 两次训练在同族上分别 0.32 与 0.24（夹住 base 的 0.28），跨族 0.771 与 0.800（夹住 base 的 0.786），没有稳定方向。
2. **训练间波动大于方法差异**：同配置两次训练同族差 0.08、跨族差 0.029，而 25 次采样的二项 95% 区间约 ±0.16。本设计的信噪比不足以分辨 <0.1 的效应——这本身是方法论结论：要谈显著性必须 ≥3 seed + 更大评测集。
3. **同族 mean 恒为 0.6327**：差异只来自「整题全过」的次数，模型对同族题的断言通过条数不变，说明它没有学到族内共享的修法。

### 5.13 最终研究结论：GRPO 能否学到可迁移的代码修复模式？

结论：**在当前 3B 模型 + 单步修复形态下，20 步 GRPO 学不到可迁移的修复模式**。三个方向逐一验证后（题面完整性 §5.9、数据多样性与难度 §5.10–§5.11、奖励形状 §5.12），瓶颈已从「数据与奖励」转移到「模型能力 + 实验信噪比」。

限制迁移的因素，按证据强度排序：

| 因素 | 证据 | 强度 |
| --- | --- | --- |
| 模型先验与能力上限 | 补全契约后 `reverse_words` 仍 0.24（§5.9）；D3 题 pass@1 全 0（§5.10）；同族 mean 恒 0.6327、断言通过条数不变（§5.12） | 强 |
| 奖励指向单题而非「修法」 | 训练侧奖励 6 档分层，但训练集仅 +0.013、留出集为负（§5.11） | 中 |
| 训练信噪比不足 | 同配置两次训练同族差 0.08，大于任何方法差异（§5.12） | 强（针对实验设计） |
| 数据量 / 族覆盖 / 奖励形状 | 已扩到 5 族 × 3 档、验证组内方差、换成稀疏奖励，仍无增益（§5.10–§5.12） | 已排除 |

后续若要继续，按优先级：① 换 7B 验证「能力上限」假设；② 每族 ≥5 题 + ≥3 seed 提高信噪比；③ 把奖励改成跨样本归一（batch 内多族混采）。当前 3B + 20 步的组合已到方法论上限，**不再加步数、加题量或换奖励形状**。

## 6. Benchmark 生成（P2-10）

目标：用强模型批量产出「初始失败 + 参考解通过 + 测试可杀死变异」的任务，补足训练/评测题量。最终 30 题全部通过复核，但结论是**题太浅，不能替代人工任务**。

| 项 | 内容 |
| --- | --- |
| 可用出题模型 | NIM 免费目录 33 个模型里通用模型多为 reasoning 型（`nemotron-3.5-lightning-30b-a3b`、`z-ai/glm-5.3-flash` 把 2048 Token 全花在思考上，content 为空），`gemma-3-*`、`starcoder2-15b` 直接 404；`poolside/laguna-xs-2.1` 可用 |
| 规格截断 | 规格 2048 Token 时 JSON 被截断（`Expecting ',' delimiter`）；抬到 4096 后不再截断 |
| 构造方式改变异注入 | 模型自述的「缺陷代码」有 1/3 能过它自己的公开测试（`initial_fail=False`）；改为用参考解单点变异生成初始代码，公开测试至少挂一条由构造保证。改后同一提示接受率 4/4（改前 3 题接受 1 题） |
| 失败尝试残留 | 原来只搬走最后一次失败，前面的留在 `tasks/` 被 `check-tasks` 当任务校验；改为每次失败立即移入 `_rejected/` |
| 跨批次去重 | 生成器原来只在单批次内查重，扩题时出现 4 对重复（Jaccard 0.83–1.0）；改为与 `tasks/` 已有任务比对，命中即弃 |
| 最终结果 | **30/30 `ok=True`**（初始失败、参考解公开+隐藏全过、变异被杀 1–4 个）、Jaccard 重复对 0；`_rejected/` 共 76 次失败尝试 |

局限：题面多为单函数小程序，与 `benchmark/tasks` 的多文件任务不同量级；部分描述点名了失败输入，提示偏强。因此生成题只落 `benchmark/generated/`，不进 `manifest.json`、不参与正式评测，只用于 on-policy 采样与 GRPO。

### 6.1 真实仓库 pilot（CS5224，10 题）

`benchmark/VARE_CS5224_realrepo_pilot/` 是从 `sctham26/CS5224-Project@219273c2`（branch `integration`）裁剪的 10 道离线可测任务：多租户隔离、作业幂等与租约恢复、上传重试、鉴权错误契约、缓存失效、S3 前缀 IAM。每题含 `repo/`（Agent 可见）、`hidden_tests/`、`solution/`、`gold.patch`、`task.json`（上游 provenance）。

| 项 | 结果 |
| --- | --- |
| 独立验证（pilot 自带 `validate_all.py`） | 10/10：初始失败、参考解公开+隐藏全过（`VALIDATION_V2.json`） |
| 首次接入 VARE `check-tasks` | `solution_ok` 10/10；`initial_fail` **10/10 为 False** → `ok=False` |
| 原因 | pilot 的缺陷只藏在隐藏测试里，公开测试初始全过；VARE 以公开测试作为 Agent 唯一可见反馈，这批任务对 Agent 没有信号 |
| 修复 | 每题从隐藏测试改写出**一条可见失败断言**（行为级，不点名修法），追加进 `repo/tests/`；`real_08` 首版用两个临时 dict 触发 CPython 对象 id 复用导致误判，改为持有引用 |
| 复核 | `check-tasks` **10/10 `ok=True`**（`initial_fail=True` 且 `solution_ok=True`），变异杀伤 0–3 不等；`killed=0/0` 的 4 题是参考解无单点可变异，不影响初始失败判定 |

结论：pilot 已可作为 VARE 任务集运行（`python -m vare check-tasks --dir benchmark/VARE_CS5224_realrepo_pilot` 退出码 0），以独立套件接入（`configs/pilot.yaml`，`runner.benchmark_dir` 指向 pilot 目录），不并入 `benchmark/manifest.json`，避免改变 w3 套件的题目集与历史可比性。

**30B direct 实跑（2026-12-15，10 题 ×1，`experiments/20261215-130554-w1-direct`）**

| 指标 | 值 |
| --- | --- |
| 成功率 | **8/10 = 0.80**（public 1.00 / hidden 0.80） |
| 步数 / 调用 | 平均 8.8 步、6.9 次调用，`tool_call_accuracy` 1.00、无效调用 0 |
| 成本 | 21.2k Token/题、33.6s/题、$0（NIM 免费额度） |

失败两题：`real_02_insufficient_peers`（10 步，peer 数量不足时应返回 `gap_type=None` 而不是 `"NONE"`）与 `real_10_tenant_bucket_iam`（13 步，ListBucket 策略要带 `s3:prefix` 条件）。两题都属于「接口契约细节」而非多文件串联失败，与 W3 §5.5 的归因一致。

分级建议：8 道 30B 可解 → L3；`real_02` / `real_10` → L4。这套题的价值在于真实仓库结构（`repo/src` + `repo/tests` + 跨模块约束），可作为 W7 上下文检索消融的天然测试场。

### 6.2 人工任务来源（task_029–056）

| 来源 | 任务 | 说明 |
| --- | --- | --- |
| 真实工程代码改造 | `task_029`–`038` | BM25 定位、LLM 判定链路、NLP 攻击文本、MNIST 非神经网络实验；去掉数据集与密钥，只留可离线验证的接口。029 文献级候选排序、030 后端状态机 + 断点续跑、031 定位/标签解耦评测、032 RRF 混合检索；033 三条预处理统一、034 按原文分组拆分、035 概率融合 + 先验校正；036 IDX 解析契约、037 训练集隔离的 PCA 卷积特征提取器、038 受控实验运行器与账本 |
| DSA5208 交付子集 | `task_039`–`050` | 项目一分布式审计、项目二降雨预测、项目三并行周期元胞与性能分组；每题保留 `provenance`（来源归档、源文件 SHA256）与「人工注入缺陷」声明，单文件 `task_impl.py` 微任务；合并时补强公开/隐藏用例与描述，统一到 VARE 口径 |
| Twitter 交付子集 | `task_051`–`055` | 有向边解析、关注关系聚合、原子化输出、分片 CSV 加载、图到 API 契约；`source` 记录上游仓库与 commit；自带 mutation 校验（把已知错误实现放回去，隐藏测试必须失败） |
| 冻结的真实仓库 | `task_056` | RAG 事实核查项目快照（`parsing.py` / `bm25.py` / `locate.py` / `judge.py` / `pipeline.py` + 4 篇语料），三处跨模块缺陷：章节段落错位、高频词 IDF 取负选错文献、判定只查陈述侧否定；纯标准库，可 Docker 离线运行 |

难度分布：easy 5、medium 25、hard 25；隐藏测试覆盖规格边界（异常类型、顺序、行号、注入式 clock/sleep），公开测试只覆盖主路径。W2 的 `task_011`–`028` 侧重跨文件连锁修改、复杂依赖/图算法与精确规格；W3 在其上增加并发、可恢复 checkpoint、泄漏隔离与账本审计。

## 7. 已定位的工程问题

| 问题 | 现象 | 处理 |
| --- | --- | --- |
| 采样温度 | temp 0.8 下 62% 轨迹零调用 | 改 0.3 + `goal_suffix`，调用量 1.37→5.26 |
| 题面 | 生成题只写「请修复」，没有验证指令 | harness 级 `agent.goal_suffix`，不改 task.json |
| 工具报错 | 模型凭空猜文件名（`cache.py`/`src`） | 报错附工作区文件清单，easy 题 0/66→4/66 |
| TRL batch | batch > 数据行数时整轮 0 步 | `clamp_batching` 夹取 |
| 训练 venv | 缺 `httpx` 导致作业秒挂 | 安装 httpx 0.29.0 |
| 家目录配额 | 50G 满，scp/下载静默失败 | HF 缓存迁 `/scratch`，清 7G pip 缓存 |
| 14 | GRPO 奖励恒为 0.05 | `score_code` 子进程硬编码 `python`，节点 `/usr/bin/python` 无 pytest，测试从未执行；40 步训练 loss/grad_norm 恒 0 | 改 `sys.executable`，加 `ensure_pytest()` 探针与 `diag` 落盘，计分改为 0.05 + 0.95 × 通过比例（W3 §5.1） |
| Recovery 持平误判退化 | 公开通过数持平也触发 rollback，丢掉当轮有效改动 | 只在严格下降时回滚，持平 `commit` 新快照（`test_recovery_keeps_changes_when_passed_ties`） |
| 无内核级隔离 | 只有目录 + git + 路径白名单 | 新增 Docker 后端（禁网、只读根、CPU/内存/PID 限额、不降级），默认仍 `local` |
| 真实仓库任务 import 失败 | 隐藏测试在工作区外执行，`PYTHONPATH` 只含工作区根，`repo/src` 下的模块 import 不到 | `PYTHONPATH` 追加 `workspace/src`（存在时），docker 分支同步 |
| `validate_task` 只认扁平 solution | `solution/src/jobs.py` 这类子目录解法不被复制，`solution_ok` 恒 False | 改为 `rglob` + 保留相对路径，突变测试同路径处理 |
| 集群队列路由 | `gpu` 队列改为 `from_route_only`，直接 `qsub` 报 `Access to queue is denied` | 一律 `qsub -q auto_free` 路由；PBS 脚本内 `#PBS -q` 同步为 `auto_free` |

## 8. 结论与下一步

1. 小模型（≤7B）在「多轮工具调用 + 跨文件修改」上不具备可训练的行为基础：SFT/DPO/RFT 三次都只是放大「调用次数」，没有改善「改对并落盘」。
2. GRPO 的「奖励退化」结论已在 5.1 作废：奖励恒 0.05 是 `score_code` 用错解释器、测试从未执行导致的实现缺陷，与模型能力无关。修复后 base 在 14 题上 pass@1 = 9/14 = 0.643，奖励分层可用，重训据此重启。
3. 判据已执行完毕：修复奖励后 base 在 14 题训练集上 pass@1 = 0.643（重复 2 次 0.75），奖励分层可用；20 步 GRPO 在训练题上 0.679→0.714，但留出集 0.743→0.700（§5.4）。**增益不可迁移，GRPO 学到的是具体题目的修法**，扩步数没有依据。
4. 单步能力是当前最干净的观测面：输出短、奖励可验证、无多轮累积误差，适合优先用它判断「小模型能不能改对代码」；但单步能力与多轮 Agent 成功率之间没有观察到传导（multi-turn 仍是 0/N）。
5. 「无提升」分支已执行：GRPO 只改善训练题的结构原因见 §5.8（近边界 + 契约明确 + 单点语义翻转才产生梯度；14 题每族 1 题无法迁移；3B 的剩余错误在契约理解与行为链）；6 道恒错题已补题面契约（§5.5）；4 条完整失败轨迹见 §5.7，其中多轮 Agent「不落盘」是核心行为缺陷。
6. 题面契约重评已完成（§5.9，作业 1799208–1799213）：6 道恒错题 5 道 0.05 → 1.00，`reverse_words` 仍 0.24，证实「缺契约而非缺能力」；代价是训练集 base 升到 0.986、13/14 题饱和，改题后的 GRPO（68/70、同分）与留出集（55/70 vs 55/70 vs 54/70）均无增益。结论：**先扩题量与难度（P2-16 方向 2），再改奖励形状（方向 3）**，否则重训没有可学信号。
7. 扩题与难度分档已执行（§5.10，作业 1799903）：训练集重建为 5 族 × 3 档共 15 题，另建同族留出 5 题与 legacy 7 题；base 校准 pass@1 **0.44**、mean_score **0.744**，D2/D3 有 7/10 题落在 0.2–0.8，区分度与分层奖励同时恢复。待返修两题（`snake_case` 全挂、`merge_ranges` 全过）后再校准一次，才启动 GRPO 20 步重训。
8. 扩容后重训仍未出现迁移增益（§5.11，作业 1810267 / 1810391–1810393 / 1810546）：15 题 20 步，训练侧奖励 6 档分层、`frac_reward_zero_std` 多数为 0，训练集 +0.013、同族留出 −0.040、跨族留出 −0.029，全部落在噪声内。数据侧前提（难度、方差、契约）已修好，**剩余唯一杠杆是方向 3 奖励形状**。
9. 奖励消融完成，最终结论（§5.12–§5.13，作业 1811364）：`sparse`（全过才 1.0）与 `dense`（0.05 + 0.95 × 比例）在同族/跨族上互有高低、无稳定方向；同配置两次训练同族差 0.08 大于任何方法差异，说明信噪比不足。**3B + 单步修复形态下，20 步 GRPO 学不到可迁移修复模式**；数据量、族覆盖、奖励形状均已排除，剩余瓶颈是模型能力上限与实验信噪比，后续应换 7B 或 ≥3 seed 扩容，不再加步数/题量/换奖励。

## 8.1 已知局限

| 级别 | 项 | 说明 |
| --- | --- | --- |
| P1 | 单次运行 | L1 除 base 外每组仅 1 次；W1/W2 基线亦为单次；单步集 base 重复 3–5 次（0.679/0.743 稳定），其余组单次 |
| P1 | 后训练结论限 1.5B–3B | 7B 只在采样诊断上测过，未做 SFT/DPO/GRPO 配对 |
| P1 | 生成题与正式任务不同量级 | 单函数小程序，题面提示偏强，只用于采样与 GRPO，不进 `manifest.json` |
| P1 | 单步集已扩容并返修 | 训练集 5 族 × 3 档 15 题、同族留出 5 题、跨族 14 题、legacy 7 题；返修 `snake_case` / `merge_ranges` 后 base pass@1 0.40 / mean 0.7414（§5.10），temp 1.0 下 14/15 题有组内方差；扩容后 GRPO 重训与奖励消融均无迁移增益（§5.11–§5.12） |
| P2 | 真实仓库 pilot 独立套件 | 10 题以 `configs/pilot.yaml` 跑通（30B 8/10），不并入 `manifest.json`，与 w3 历史数字不混算（§6.1） |
| P2 | 矩阵产物归档不全 | 6 份历史矩阵报告已入 `experiments/archive-vare-matrix/`，早期零散单题报告未逐一回溯 |
| P2 | Adapter 归档不全 | 本地 7 个（sft-fix-e10 / dpo / grpo-step2 / grpo-step40 / grpo-step20-15t / grpo-step20-sparse / legacy-grpo-flat）；1.5B 系列、`3b-sft-e10`、`3b-sft-cl12` 在集群（结论为负向，不影响复算） |

## 9. 复现

```bash
python scripts/make_step_set.py                 # 生成并自检 14 题训练集
python scripts/make_step_set.py --set holdout   # 生成并自检 14 题留出集
qsub -q auto_free -v SET=benchmark/generated/step_holdout,REPEAT=5,TAG=holdout-base scripts/step_eval.pbs
qsub -q auto_free -v SET=benchmark/generated/step_holdout,REPEAT=5,TAG=holdout-grpo2,PORT=8072,ADAPTER=adapters/qwen25-coder-3b-grpo-step2 scripts/step_eval.pbs
# 改题后 6 组重评（§5.9）：SET 取 step / step_holdout，TAG 取 {train,holdout}-{base,grpo2,grpo40}-fix，PORT 依次 8071/8072/8073
qsub -q auto_free -v SET=benchmark/generated/step,REPEAT=5,TAG=train-grpo40-fix,PORT=8073,ADAPTER=adapters/qwen25-coder-3b-grpo-step40 scripts/step_eval.pbs
qsub -q auto_free -v REPEAT=2 scripts/step_eval.pbs   # 只评测：起服务 → step-eval（TAG 区分产物）
qsub -q auto_free scripts/step_pipeline.pbs           # base 评测 → GRPO 训练 → adapter 评测
MODEL=Qwen/Qwen2.5-Coder-3B-Instruct OUT=adapters/qwen25-coder-3b-grpo-step \
  MAX_STEPS=20 NUM_GEN=8 BATCH=8 qsub -q auto_free scripts/train_grpo.pbs
python -m vare check-tasks --dir benchmark/generated   # 生成题全量复核
```

集群 `gpu` 队列改为 `from_route_only`，直接 `qsub` 会报 `Access to queue is denied`，必须经 `auto_free` 路由。

## 附录 A：W3 工程产出（P0-1 ~ P0-4）

| 项 | 内容 | 证据 |
| --- | --- | --- |
| P0-1 Recovery 回滚条件 | 只在公开通过数**严格下降**时回滚；持平视为有效改动，保留并 `commit` tie 快照；回滚与回滚后重验耗时计入墙钟 | `tests/test_strategy.py::test_recovery_keeps_changes_when_passed_ties`、`test_recovery_rolls_back_regression` |
| P0-1 回归 | 退化题 `021/039/042/045` × recovery（30B，3 轮上限）**4/4 全过**：021 1 轮 / 039 1 轮 / 042 2 轮（撞 `max_steps` 仍 hidden 通过）/ 045 1 轮，`invalid_call_rate` 0.0；修复前同四题成功率 0–0.33。仍为单次运行，正式结论需 ×3 重复 | `experiments/20261212-215041-w1-recovery/report.json` |
| P0-2 Docker 执行后端 | [vare/execution.py](../vare/execution.py) + [docker/sandbox.Dockerfile](../docker/sandbox.Dockerfile)；`runner.sandbox_backend=local/docker`，容器内 `--network none`、`--read-only` + tmpfs `/tmp`、`--cpus/--memory/--pids-limit`、`no-new-privileges`；Verifier 与 `run_tests` 共用；daemon 缺失直接抛 `DockerError`，不降级 | `tests/test_execution.py`（daemon 可用时真跑容器）；docker 后端实跑 task_001：public 1 / hidden 2，success=true |
| P0-3 真实仓库任务 | [task_056](../benchmark/tasks/task_056/task.json)：RAG 事实核查项目冻结快照（parsing/bm25/locate/judge/pipeline 五模块 + 4 篇语料），三处跨模块缺陷；manifest 56 题，L4 13 题 | 初始公开测试失败、参考解公开+隐藏全过（`tests/test_benchmark.py`）；30B direct 实跑：公开过、隐藏挂（只修两处，未发现 BM25 IDF 缺 `1+` 平滑），13 步 / 63.5k Token / 157s |
| P0-4 轨迹数据管线 | `python -m vare data`：trajectory.jsonl 还原 chat 消息（tool_call_id 对齐）→ 清洗（无工具调用 / harness_error / 全无效 / 轨迹残缺）→ 按任务内容去重 → 质量标注 success/partial/failure → 按任务哈希划 train/val/test | 本地 61 条真实轨迹产出 60 样本（success 30 / partial 7 / failure 19 / unknown 4），train 42 任务、val 7、test 7；`tests/test_dataset.py` 7 项全绿 |

## 附录 B：交付产物与复现路径（P3-14 / P3-15）

产物按「代码 → 配置 → 数据 → 模型 → 结果」五层归档，每一层都能独立复算上一层的结论。

| 层 | 内容 | 位置 |
| --- | --- | --- |
| 代码 | Agent/工具/Verifier/策略层/训练/评测/生成器，`pytest` 279 项 | [vare/](../vare/)、[tests/](../tests/) |
| 配置 | `default` / `nim` / `local-base-sft-dpo` / `local-gen`，密钥只走环境变量 | [configs/](../configs/) |
| 数据 | 轨迹数据管线（784 样本 / 45 偏好对）、单步训练集 15 题 + 同族留出 5 题 + 跨族留出 14 题 | `data/`（gitignore）、[benchmark/generated/](../benchmark/generated/)、[scripts/make_step_set.py](../scripts/make_step_set.py) |
| 模型 | 10 个 LoRA adapter 的基座/超参/种子/数据与复现命令；本地归档 7 个（sft-fix-e10 / dpo / grpo-step2 / grpo-step40 / grpo-step20-15t / grpo-step20-sparse / legacy-grpo-flat），GRPO adapter 均含 `reward_rows.jsonl` | [adapters/MANIFEST.md](../adapters/MANIFEST.md)（1.5B 系列、`3b-sft-e10`、`3b-sft-cl12` 在集群） |
| 结果 | W1/W2 矩阵与强模型对照、W3 后训练与单步实验、生成题与真实仓库 pilot 复核；6 份历史矩阵报告在 `experiments/archive-vare-matrix/` | 本报告、[REPORT-W1](REPORT-W1.md)、[REPORT-W2](REPORT-W2.md)、`experiments/*/report.json` |

## 附录 C：已完成任务索引（原 PLAN 已完成项）

原 `PLAN.md` 中已完成任务连同验收结论并入本附录，`PLAN.md` 已合并到 [STATUS.md](../STATUS.md)。

| 任务 | 验收结论 | 证据 |
| --- | --- | --- |
| P3-16 失败案例补齐 | 4 条完整轨迹 + 1 条「轮内打转」已落盘，可回溯到 `logs/` 与 `experiments/` | §5.7 |
| P2-15 题面补验收契约 | 6 道恒错题 5 道 0.05→1.00（`reverse_words` 仍 0.24）；代价是训练集被推到 0.986 饱和，13/14 题恒 1.00，据此转向扩题量 | §5.9（作业 1799208–1799213） |
| P2-16 方向 1：任务规格完整性 | 「缺契约而非缺能力」成立，但题面补全会把题打穿，必须与方向 2 同时做 | §5.9 |
| P2-16 方向 2：数据多样性与难度 | 训练集重建为 5 族 × 3 档 15 题 + 同族留出 5 题 + 跨族留出 14 题；base pass@1 0.40 / mean 0.7414，D2 4/5、D3 5/5 落在 0.2–0.8，无死题无饱和；temp 1.0 复测 14/15 题有组内方差（std 0.116–0.380） | §5.10（作业 1799903 / 1809582 / 1809945）；扩容后重训仍无增益见 §5.11（作业 1810267 + 三段评测） |
| P2-17 奖励消融 | `sparse`（全过才 1.0）与 `dense`（0.05 + 0.95 × 比例）在同族/跨族互有高低、无稳定方向；同配置两次训练同族差 0.08，大于方法差异 | §5.12（作业 1811187 / 1811364 + 六段评测） |
| P2-18 最终研究结论 | 3B + 单步修复形态下 20 步 GRPO 学不到可迁移修复模式；数据量/族覆盖/奖励形状已排除，瓶颈为模型能力上限与实验信噪比 | §5.13 |


复现路径三层，按代价递增：

1. **离线**（无 GPU、无 API）：`python -m vare check-tasks --dir benchmark/generated`、`--dir benchmark/VARE_CS5224_realrepo_pilot`、`python scripts/make_step_set.py [--set holdout]`、`pytest` —— 校验任务可解性与两套单步集隔离。
2. **单步评测**（1 卡）：`scripts/step_eval.pbs` 起本地 OpenAI 兼容服务 + `vare step-eval`，base 与 adapter 同题同预算配对，`REPEAT` 控制重复。
3. **训练**（1 卡）：`scripts/train_sft.pbs` / `train_dpo.pbs` / `train_grpo.pbs`，超参与产物目录见 `adapters/MANIFEST.md`。

交付层面的已知缺口：1.5B 系列、`3b-sft-e10`、`3b-sft-cl12` 三个 adapter 仍在集群（结论均为负向，不影响本地复算）；SFT-fix-e10、DPO、两个 GRPO adapter 与 6 份历史矩阵报告已在本地归档。

# VARE

Verifiable Agentic Reliability & Evaluation。W1 交付一个最小但完整、可复现、可评测的 LLM Coding Agent：模型通过工具调用搜索/读取/修改代码并在隔离工作区跑测试，全过程落轨迹，供后续 SFT/DPO/GRPO 使用。

当前进度与剩余待办见 [STATUS.md](STATUS.md)（已合并原 PLAN），分周报告见 [W1](report/REPORT-W1.md)｜[W2](report/REPORT-W2.md)｜[W3](report/REPORT-W3.md)。

## 安装

```bash
cd VARE
python -m pip install -e ".[dev]"    # pydantic + PyYAML + httpx + pytest，无 Agent 框架
```

不安装也能直接运行：在仓库根目录执行 `python -m vare ...`（包已在工作目录内）。本机依赖（pydantic 2.12.4 / PyYAML / httpx 0.28.1 / pytest 9.1.1）已就绪时可跳过安装。

## 密钥与配置

配置在 `configs/default.yaml`，可用 `-c other.yaml` 或环境变量 `VARE_CONFIG` 指定别的文件。

**密钥不入配置文件**：YAML 里只写环境变量名，实际值从环境读取。

```bash
# Windows PowerShell
$env:VARE_API_KEY = "sk-..."

python -m vare doctor      # 打印生效配置与密钥是否就位，永不回显密钥
```

配置分层：`configs/default.yaml` → `-c/--config` 或 `$VARE_CONFIG` 覆盖 → 密钥仅环境变量。未覆盖字段自动回落到默认值。

现成配置：[configs/nim.yaml](configs/nim.yaml) 使用 NVIDIA NIM 免费额度（`NVIDIA_API_KEY`，模型 `nvidia/nemotron-3.5-lightning-30b-a3b`）：

```bash
python -m vare -c configs/nim.yaml run --task task_001
python -m vare -c configs/nim.yaml evaluate --suite w3
```

主要配置项：

| 段 | 字段 | 说明 |
| --- | --- | --- |
| model | name / base_url / api_key_env | 模型名、OpenAI 兼容端点、密钥环境变量名 |
| model | temperature / max_tokens / timeout_s | 采样与单次请求超时 |
| model | prompt_usd_per_1m / completion_usd_per_1m | 成本换算单价 |
| agent | max_steps / token_budget / cost_budget_usd / wall_clock_s | 四类硬性终止条件 |
| tools | root / allow_write / denied_globs | 工具可访问范围与禁读路径 |
| tools | max_file_chars / max_output_chars / shell_timeout_s | 输出与执行时间上限 |
| runner | python / pytest_args / test_timeout_s | 测试执行方式 |
| runner | benchmark_dir / workdir_root / logs_dir / experiments_dir | 任务、工作区、日志、实验汇总位置 |
| runner | strategy / max_rounds / repeat | 默认策略、多轮策略轮数上限、每任务重复次数 |
| runner | sandbox_backend / docker_image / docker_cpus / docker_memory / docker_pids_limit | 执行后端与容器限额；`docker` 后端禁网、根文件系统只读、`/tmp` 用 tmpfs |

## 运行

```bash
python -m vare doctor                          # 环境自检
python -m vare run --task task_001             # 单任务：沙箱 + Agent + 公开/隐藏验证
python -m vare run --task task_001 --keep      # 保留隔离工作区便于排查
python -m vare run --goal "修复 xxx" --path .   # 不进 benchmark 的自由任务
python -m vare run --task task_001 --mock s.json  # 用脚本化 MockModel 离线跑通（不耗 API）
python -m vare evaluate --suite w3             # 默认跑 L2–L4（跳过恒过的 L1）
python -m vare evaluate --suite w3 --levels all   # 全部 56 题
python -m vare evaluate --suite w3 --levels L1    # 只跑 L1 回归
python -m vare evaluate --suite smoke --smoke     # 5 题冒烟，验证 harness 本身
python -m vare evaluate --tasks task_001,task_003
python -m vare evaluate --suite w3 --strategy recovery --repeat 3   # 四组对照之一，重复 3 次取中位数
python scripts/run_matrix.py                                        # 只估算：运行次数 / 时长 / Token
pytest                                         # 单元测试 + 56 任务可解性校验
```

单任务流程：复制任务仓库到 `.vare_workspaces/<run_id>/repo` → git 基线提交 → Agent 在该副本内运行 → 采集 diff → 跑公开测试 → 跑隐藏测试（工作区外临时目录）→ 清理副本。

### 策略与 Recovery

`--strategy` 四选一，同一套 harness、同一预算：

| 策略 | 行为 | 用途 |
| --- | --- | --- |
| `direct` | 单轮，Agent 自修自验 | 基线 |
| `retry` | 失败即重置到基线重跑，最多 `max_rounds` 轮，不给反馈 | 隔离"重采样"收益 |
| `verifier` | 每轮结束跑公开测试，失败摘要回灌，同工作区续修 | 验证反馈收益 |
| `recovery` | verifier + 最佳快照跟踪；公开通过数**严格下降**才判退化并 `git rollback` 到最佳快照，持平则保留当轮修改并更新快照 | 抗退化 |

Recovery 状态点在 git 里：每轮公开通过数创最佳或持平即 `commit` 快照，仅当通过数严格下降时 `reset --hard` 回滚并重新验证（回滚与重验耗时计入墙钟），报告里 `rolled_back` 标记是否触发。`--repeat N` 让每任务跑 N 次，`report.json` 的 `per_task` 给出中位数与标准差（时长、Token、轮数、成功率）。

### 执行后端

`runner.sandbox_backend` 二选一：

| 后端 | 行为 |
| --- | --- |
| `local`（默认） | 本机直接跑 pytest，隔离靠独立目录 + git 基线 + 路径白名单 |
| `docker` | 每次 pytest 包进 `docker run`：`--network none`、`--read-only` + tmpfs `/tmp`、`--cpus/--memory/--pids-limit`、`no-new-privileges`，工作区以可写方式挂到 `/workspace` |

```bash
docker build -t vare-sandbox:latest -f docker/sandbox.Dockerfile .   # 镜像内只装 pytest
python -m vare -c configs/nim.yaml run --task task_001 --keep        # 配 sandbox_backend: docker 生效
```

daemon 不可用或镜像缺失时直接报错，不静默回退到 `local`。

集群批量对照用 `scripts/run_matrix.py`：默认只打印估算（`L1 冒烟 5 题 + L2–L4 × 4 策略 × 3 次 = 377 次运行`），加 `--execute` 才真正跑，结果按策略落到 `experiments/<时间戳>-matrix/<strategy>/report.json` 与 `summary.json`。

### 轨迹数据集

```bash
python -m vare data                      # logs/ + experiments/ → data/
python -m vare data --logs logs --out data --seed 7
```

每个 `logs/<run_id>/trajectory.jsonl` 还原成 chat 消息（system + 目标 + assistant 工具调用 + tool 结果 + 终答），再按 `experiments/*/report.json` 标注质量：

| 字段 | 含义 |
| --- | --- |
| `quality` | `success` / `partial`（公开过隐藏挂）/ `failure` / `unknown`（无对应报告） |
| `split` | 按任务哈希划分 train/val/test，同一任务不跨集合 |
| `stats` | 步数、工具调用数、无效调用、Token、public/hidden 结果 |

清洗规则：无工具调用、`harness_error`、全部调用无效、缺 `run_start`/`run_end` 的轨迹直接丢弃；消息序列完全相同的重复运行只留第一条。输出 `data/dataset.jsonl` + `train/val/test.jsonl` + `stats.json`，均不进版本库。

### SFT 训练

训练只在集群 GPU 上跑，本地不训练模型，只做数据校验与冒烟：

```bash
python -m vare train --dry-run            # 本地：只统计样本/Token 估算，不 import torch
python -m vare train --limit 8 --epochs 1 # 本地或登录节点小样本冒烟（无 GPU 时会退化为 CPU）
```

基座 `Qwen/Qwen2.5-Coder-1.5B-Instruct`（默认），LoRA（r=16 / alpha=32 / dropout=0.05，全部线性层），bf16 + gradient checkpointing，per-device bs=2 × grad_accum=8，lr 1e-4，cosine + 3% warmup，3 epoch，单样本最长 8192 Token。换模型/预算用环境变量（3B 用 `MODEL=Qwen/Qwen2.5-Coder-3B-Instruct EPOCHS=10 OUT=adapters/qwen25-coder-3b-sft-e10`）。

损失掩码：`vare/train/dataset.py` 用 `apply_chat_template` 逐轮渲染定位每条 assistant 消息（`head = 渲染到生成提示`、`turn = 渲染到本轮结束`，断言 `text` 以二者为前缀），按字符偏移把 assistant 段的 token 写入 labels，system/user/tool 段置 `-100`；工具调用轮的 `tool_calls` 结构也在监督范围内。截断为右侧硬截断。训练前先过 `vare/chatml.py` 的 `openai_to_hf`：数据里 `arguments` 是字符串，不转 dict 会被模板二次转义，与推理服务看到的格式不一致。

集群提单（`scripts/train_sft.pbs`，`gpu` 队列 1 卡 8 核 32G 24h）：

```bash
scp scripts/train_sft.pbs songsifan@vanda:~/
ssh songsifan@vanda "cd ~/vare2 && MODEL=Qwen/Qwen2.5-Coder-3B-Instruct EPOCHS=10 LIMIT=40 OUT=adapters/qwen25-coder-3b-sft-e10 qsub ~/train_sft.pbs"
```

PBS 内先用 `~/vare` 里归档的 `logs/` + `experiments/` 生成数据集（`deploy2.sh` 会重建 `~/vare2`，历史轨迹必须显式 `--logs ~/vare/logs --experiments ~/vare/experiments`），再用 `~/vare_train` 训练。产物落在 `OUT`（默认 `adapters/qwen25-coder-1.5b-sft/`：adapter + tokenizer + `train_meta.json`，含 loss 曲线与样本/Token 统计）。`LIMIT` 非 0 时只取前 N 条样本，用于小预算对照。

训练环境独立于评测环境：`~/vare_train`（torch 2.15 cu121 + transformers + peft + accelerate + datasets），`~/vare_py` 不动。训练 venv 只装训练依赖，因此集群上跑 `python -m vare.train.sft`（纯标准库入口），不经过 `vare.cli`。

### SFT 评测

集群没有 vLLM，`vare/serve.py` 用 transformers + peft 起一个 OpenAI 兼容的最小服务（HTTP 只用标准库，生成串行），`vare evaluate` 直接打本地端口做 Base/SFT 配对评测：

```bash
python -m vare.serve --dry-run                              # 本地：只校验消息转换与工具调用解析，不 import torch
python -m vare.serve --port 8021                            # 基座
python -m vare.serve --port 8021 --adapter adapters/qwen25-coder-1.5b-sft
```

- 请求：OpenAI 消息 → chat template，`tool_calls.function.arguments` 必须转 dict（Qwen 模板用 `arguments | tojson`，字符串会被转义成字面量），`tools` 原样交给 `apply_chat_template`；这一层在 [vare/chatml.py](vare/chatml.py)，训练与推理共用，避免两侧渲染不一致。
- 回复：把 `<tool_call>{"name": ..., "arguments": {...}}</tool_call>` 拆成 OpenAI `tool_calls` 并返回 `usage`；非法块留在正文里当普通文本。`<tool_call>` 标记必认（工具名不校验）；json 代码块与裸 JSON 只有在工具名在本次 `tools` 里声明、且不含 `name/arguments/parameters` 之外的字段时才认，裸 JSON 还要求整段以 `{` 开头。JSON 解析用 `strict=False`：小模型把多行代码直接写进 `new_string` 时会产生裸换行，不算调用失败。
- 配对配置：`configs/local-base.yaml` / `configs/local-sft.yaml`，除 `model.name` 外完全一致（temperature 0、max_tokens 1024、16 步、600s 墙钟、direct 策略），`runner.python` 指向评测 venv。

集群多阶段作业 `scripts/eval_sft.pbs`：先起基座服务跑 `--suite w3-base`，再换 adapter 重启跑 `--suite w3-sft`，`--levels L2,L3` 同任务集同预算，最后打印两组指标。

```bash
scp scripts/eval_sft.pbs songsifan@vanda:~
ssh songsifan@vanda "cd ~/vare2 && MODEL=Qwen/Qwen2.5-Coder-3B-Instruct ADAPTER=adapters/qwen25-coder-3b-sft-e10 PORT=8021 qsub scripts/eval_sft.pbs"
```

`MODEL` / `ADAPTER` 必须成对（3B adapter 不能挂到 1.5B 上），`LEVELS` 默认 `L2,L3`（19 题）。作业结束会打印所有 `experiments/*-w3-{base,sft}-*/report.json` 的关键指标，多份历史报告按时间戳区分，取最新一对。

`scripts/serve_smoke.pbs` 是单题冒烟：起服务 → 发一次带工具的请求 → 打印 content/tool_calls/usage → 退出，确认真模型上的模板与解析都正常，再烧长作业。

### DPO 偏好数据与训练

偏好对从同一任务的成功/失败轨迹里构造，不引入新采样：

```bash
python -m vare pref                                                # data/dataset.jsonl → data/dpo/train.jsonl + train.stats.json
python -m vare dpo --dry-run                                       # 只统计 pair 数 / 字符数 / Token 估算
```

配对规则（[vare/data/preference.py](vare/data/preference.py)）：只用指定划分（默认 `train`）的任务；`chosen` 取 `success` 且优先 Token 少的（离当前策略近、可学），`rejected` 取 `partial` 优先、其次 `failure`；每对的 `prompt`（system + user）必须逐字一致，否则丢弃；单对字符数超过 `--max-chars`（默认 12000）或重复的直接剔除；每任务最多 `--max-pairs` 对。统计会打印丢弃原因（`other_split` / `no_positive_task` / `prompt_mismatch` / `too_long` / `duplicate`）。

训练走 TRL `DPOTrainer`（[vare/train/dpo.py](vare/train/dpo.py)）：LoRA（r=16）在已训好的 SFT adapter 上继续，`ref_model=None` 由 PEFT 关闭 adapter 隐式给出参考模型；`beta=0.1`、lr 5e-5、bs=1 × grad_accum=8、`max_length` 4096。数据在训练前用 chat template 渲染成 `prompt` / `chosen` / `rejected` 三段字符串，chosen/rejected 只保留 prompt 之后的部分，与推理服务的渲染路径一致（同样过 `openai_to_hf`）。

```bash
ssh songsifan@vanda "cd ~/vare2 && MODEL=Qwen/Qwen2.5-Coder-3B-Instruct ADAPTER=adapters/qwen25-coder-3b-sft-fix-e10 OUT=adapters/qwen25-coder-3b-dpo qsub scripts/train_dpo.pbs"
```

评测复用 `scripts/eval_sft.pbs`，用 `TAG=dpo` + `ADAPTER=<DPO adapter>` + `configs/local-dpo.yaml`，与原 base/sft 同题同预算配对比较。

### GRPO（单步修复 + 可验证奖励）

拒绝采样 SFT 需要成功轨迹，而 3B/7B 在 AI 生成题上的成功率只有 1.5–6%（见 [report/REPORT-W3.md](report/REPORT-W3.md)），拿不到足量正样本。GRPO 不需要成功轨迹：把任务压成单步决策，奖励直接来自公开测试。

```bash
python -m vare grpo --data benchmark/generated --model Qwen/Qwen2.5-Coder-3B-Instruct \
  --out adapters/qwen25-coder-3b-grpo --limit 8 --max-steps 2 --num-generations 2 --batch-size 2
ssh songsifan@vanda "cd ~/vare2 && MODEL=Qwen/Qwen2.5-Coder-3B-Instruct LIMIT=8 MAX_STEPS=2 NUM_GEN=2 BATCH=2 qsub scripts/train_grpo.pbs"
```

数据形态（[vare/train/grpo.py](vare/train/grpo.py)）：每题 input = 任务描述 + 缺陷实现文件全文，输出 = 修复后的整份文件（`python` 代码块）。奖励 = 在临时工作区跑公开测试的通过比例（`0.05 + 0.95 × 通过比例`，解析不出代码块为 0，全过为 1），逐条 completion 计算，因此奖励天然稠密。

三个已知坑：奖励子进程必须用 `sys.executable` 且**训练 venv 也要装 pytest**——计算节点 `/usr/bin/python` 没有 pytest，硬编码 `python` 会让测试从不执行、奖励恒为保底分（`ensure_pytest()` 已在训练与 `step-eval` 前探针，缺失直接报错）；训练 venv 还需要 `httpx`（`vare` 包导入链会用到）；`per_device_train_batch_size` 必须 ≤ 数据行数且能被 `num_generations` 整除，否则 TRL 丢掉整批、训练 0 步——`clamp_batching` 已自动夹取。

单步能力单独评测（不经过 Agent 循环）：

```bash
python scripts/make_step_set.py                     # 训练集 15 题（5 族 × 3 档）→ benchmark/generated/step
python scripts/make_step_set.py --set holdout_same  # 同族留出 5 题 → benchmark/generated/step_holdout_same
python scripts/make_step_set.py --set holdout       # 跨族留出 14 题 → benchmark/generated/step_holdout
python scripts/make_step_set.py --set legacy        # 旧题归档 7 题 → benchmark/generated/step_legacy
python -m vare step-eval --dir benchmark/generated/step_holdout_same --repeat 5 --out experiments/step-base
```

四套题的分工（`test_step_eval.py` 守函数名两两不重叠、每族 3 题且 D1/D2/D3 各一）：

| 集合 | 题量 | 用途 |
| --- | --- | --- |
| `step` | 15 = 5 族 × 3 档 | GRPO 训练集。族按修法分（F1 边界差一 / F2 空值缺省 / F3 返回契约 / F4 文本规范化 / F5 聚合结构），档按「改几处 + 几条契约」分（D1 单行、D2 2–3 行 + 边界、D3 ≥3 个语义点）；D2/D3 用多断言，靠 `0.05 + 0.95 × 通过比例` 产生分层奖励 |
| `step_holdout_same` | 5 | 同族新题，测「同族修法」能否迁移到没见过的函数 |
| `step_holdout` | 14 | 跨族留出，保留 W3 §5.4 的「跨族迁移」口径，与上一行构成同族/跨族双对照 |
| `step_legacy` | 7 | 改题前的旧训练题，不参与训练与评测，只用于历史数字回归 |

GRPO 只用 `step` 训练。集群提交需走路由队列：`qsub -q auto_free -v SET=benchmark/generated/step_holdout_same,REPEAT=5,TAG=same-base scripts/step_eval.pbs`。

6 道曾恒错的题（`first_index` / `normalize_space` / `parse_bool` / `safe_div` / `percent_change` / `reverse_words`）题面已补输入/输出/边界契约，`tests/test_step_eval.py::test_six_contract_tasks_have_explicit_contract` 守回归；改题后的 base / GRPO 重评已完成（W3 §5.9），结论是题面补全会把题打穿，需靠上面的族内扩容与难度上探恢复区分度。

## Benchmark

`benchmark/manifest.json` 列出 `w3` 套件 56 个任务（W1 的 10 个 + W2 新增 18 个 + W3 新增 27 个 + 真实仓库任务 1 个），每条带 `level` 分级，每个任务目录包含：

```
benchmark/tasks/task_001/
  task.json        任务描述（作为 Agent 的目标）、难度、标签
  repo/            初始代码 + Agent 可见的公开测试
  hidden_tests/    隐藏验收测试（不复制进工作区）
  solution/        参考解，仅用于校验任务可解，Agent 不可见
```

覆盖类型：bug 修复、函数/类实现、数据处理、跨文件修改。`pytest tests/test_benchmark.py` 会验证每个任务初始公开测试失败、套用参考解后公开与隐藏测试全部通过。

### AI 生成任务

```bash
python -m vare check-tasks                      # 全量校验：初始失败 / 参考解通过 / 变异杀死 / 去重
python -m vare generate --count 10 --out benchmark/generated
```

生成流程（[vare/generator.py](vare/generator.py)）：强模型给出 JSON 规格（实现 + 公开测试 + 隐藏测试 + 参考解）→ 落盘成任务目录 → **用参考解的单点变异构造初始缺陷代码**（[vare/generate.py](vare/generate.py) 的 `mutated_variants`），要求公开测试至少一条失败 → 再跑 `validate_task`：初始失败、参考解公开+隐藏全过、变异被隐藏测试杀死、任务间 Jaccard 去重。校验失败把 pytest 输出回灌给模型重试，3 次仍失败则移入 `_rejected/`。

初始缺陷由变异构造而不是模型自述，是因为小模型经常写出「能过自己公开测试的缺陷代码」（实测接受率约 1/3，主因 `initial_fail=False`）；改成构造后初始失败是确定性的。生成题只落 `benchmark/generated/`，不进 `manifest.json`，不参与正式评测。


### 分级

`level` 按实测结果与设计难度统一排序，新旧任务合并在同一把尺子上：

| 级别 | 数量 | 任务 | 口径 |
| --- | --- | --- | --- |
| L1 | 24 | `task_001`–`014`、`017`–`020`、`022`–`024`、`026`–`028` | 原 W1/W2 任务中实测全对 |
| L2 | 4 | `task_015`、`016`、`021`、`025` | 原任务中隐藏测试未过（公开通过） |
| L3 | 15 | `task_029`–`031`、`033`–`037`、`039`、`041`、`043`、`044`、`047`、`051`、`052` | 新增中等难度 |
| L4 | 13 | `task_032`、`038`、`040`、`042`、`045`、`046`、`048`–`050`、`053`–`056` | 新增较难：接口设计 / 多阶段验收 / hard 难度 + 真实仓库任务 |

L1 全部实测通过、对策略差异零信息，默认不参与 `evaluate`（默认 `--levels L2,L3,L4`）。其中 5 道标记 `smoke`（`task_001` 单文件、`006` 跨文件、`010` 配置合并、`023` 并发、`027` 状态机），用来快速验证 harness 本身（工具调用、沙箱、pytest 解析、隐藏测试隔离），`--smoke` 单独跑，约 1 分钟。

小模型后训练对照反过来要用 L1：3B base 只能解 4/24，L2–L4 对它是全 0，只有 L1 能区分 base / SFT / DPO。命令：`LEVELS=L1 TAG=sft ADAPTER=adapters/<tag> qsub scripts/eval_sft.pbs`。

### 任务来源

`task_029`–`056` 分别来自真实工程代码改造、DSA5208 / Twitter / CS5224 交付子集与冻结的真实仓库，逐条对照见 [REPORT-W3.md](report/REPORT-W3.md) §6.2。W2 的 `task_011`–`028` 侧重跨文件连锁修改、复杂依赖/图算法与精确规格；W3 在其上增加并发、可恢复 checkpoint、泄漏隔离与账本审计。

真实仓库 pilot（CS5224 SPIP）：从 `sctham26/CS5224-Project@219273c2` 裁剪的 10 道离线可测任务，目录 `benchmark/VARE_CS5224_realrepo_pilot/`（`repo/src` + `repo/tests` + `hidden_tests` + `solution` + `gold.patch`）。每题补了一条**可见失败断言**，因此 Agent 有可执行反馈；`check-tasks` 10/10 `ok=True`。

真实仓库作为独立套件运行（不改 w3 的题目集与历史口径）：

```bash
python -m vare -c configs/pilot.yaml evaluate --levels all --repeat 1
python -m vare -c configs/pilot.yaml run --task real_05_worker_lease --keep
```

30B direct 基线：**8/10**（public 1.00 / hidden 0.80），8.8 步、6.9 次调用、21.2k Token/题、33.6s/题；失败两题 `real_02`（peer 不足应返回 `gap_type=None`）、`real_10`（ListBucket 需 `s3:prefix` 条件）。按结果分级：8 题 L3、2 题 L4。

## 目录

```
VARE/
  vare/
    config.py       统一配置与密钥读取
    cli.py          python -m vare 入口
    trace.py        JSONL 轨迹与终态快照
    execution.py    执行后端：local / docker
    serve.py        OpenAI 兼容本地推理服务（transformers + LoRA，供配对评测）
    agent/          模型适配器、四工具、Agent Loop
    runner/         任务schema、git 沙箱、pytest Verifier、策略层（strategy.py）、任务编排
    evaluation/     指标汇总与报告
    data/           轨迹数据管线（logs/experiments → SFT JSONL；同任务成功/失败 → DPO 偏好对）
    train/          SFT（chat template 损失掩码 + LoRA）与 DPO（TRL DPOTrainer）
  benchmark/        manifest.json + 56 个任务；benchmark/generated/ 为 AI 生成题与单步校准集（不参与正式评测）；benchmark/VARE_CS5224_realrepo_pilot/ 为真实仓库 pilot（独立套件，30B 8/10）
  configs/          default.yaml、nim.yaml、pilot.yaml、local-base/local-sft/local-dpo.yaml（本地服务配对）
  docker/           执行沙箱镜像 Dockerfile
  scripts/          run_matrix.py 四策略对照；train_sft/train_dpo/train_grpo.pbs 训练；serve_smoke/eval_sft/step_eval/step_pipeline.pbs 配对评测；make_step_set.py 单步题生成；sample_rft.pbs 拒绝采样
  adapters/         LoRA adapter 与归档清单（MANIFEST.md：8 个 adapter 的基座/超参/种子/复现命令）
  data/             轨迹数据集与偏好对输出（gitignore，`python -m vare data` / `pref` 生成）
  tests/            单元测试
  report/           W1 基础设施与首轮策略、W2 四策略矩阵与强模型对照、W3 后训练与 Benchmark
  experiments/      每次 evaluate 的 report.json
  logs/             <run_id>/trajectory.jsonl、result.json、config.json
```

## 实验记录规范

1. 每次运行产出唯一 run_id，目录 `logs/<run_id>/`：`trajectory.jsonl`（run_start / assistant / tool / run_end 逐事件）、`result.json`（终态与用量）、`config.json`（生效配置快照，只含密钥是否存在的标记）。
2. `experiments/<时间戳>-<suite>/report.json` 保存每个任务的成败、公开/隐藏测试结果、步数、工具调用与无效数、Token、成本、墙钟、改动文件，以及汇总指标。
3. 失败运行同样保留，不覆盖、不删除；禁止以测试集调参，禁止伪造结果。
4. 结论必须能由 `logs/` + `experiments/` 复算；仅代码存在不算完成，须有实际运行证据。

## 指标口径

任务成功 = 公开测试通过 且 隐藏测试通过。汇总指标：`success_rate`、`public_pass_rate`、`hidden_pass_rate`、`invalid_call_rate`、`tool_call_accuracy`、`avg_steps`、`total_tokens`、`avg_tokens`、`total_cost_usd`、`avg_wall_clock_s`、`success_per_1m_tokens`、`success_per_usd`。

`--repeat N`（N>1）时额外给：`task_count`（任务数）、`run_count`（运行数）、`success_rate_mean/median/std`、`wall_clock_median_s`、`wall_clock_within_task_std_s`、`tokens_median`、`tokens_within_task_std`、`rounds_median`。`_std` 为总体标准差，`within_task_std` 是各任务重复内波动的均值，用来区分"任务间难度差异"和"同任务重跑抖动"。

**预算口径**：总预算 = 单轮预算（与 direct 相同份额度）。多轮策略每轮开始前扣减已消耗的步数 / Token / 墙钟 / 费用（`Budget` 传入 `AgentLoop`），验证与回滚耗时计入墙钟。报告中 `budget_tokens_ceiling`、`budget_wall_clock_s_ceiling` 是预算上限，与实际消耗 `total_tokens`、`total_wall_clock_s` 并列给出，分别回答"预算相同"与"消耗相同"。单轮超支属正常终止：额度夹到 0 后不再调用模型，实际用量与超支量分别记入 `budget_tokens_overrun` / `budget_wall_clock_s_overrun`（`budget_overrun_tasks` 统计超支任务数），不会因超支抛异常。连续两轮公开测试结果（通过数 + 失败用例集合）完全相同时判定无进展，提前终止。单任务抛异常只生成 `stop_reason="harness_error"` 的失败记录（`harness_error_tasks` 计数），不中断整批。

`runner.python` 留空时使用当前解释器（`sys.executable`），跨机器无需改配置。

## 实验结论

一句话：策略增益有上限，模型能力是主要限制；小模型后训练在 Agent 多轮任务上全负向；GRPO 修复奖励解释器后 14 题口径单步 pass@1 达 0.643，但重建 15 题集后的 20 步重训与奖励消融均无迁移增益——3B + 单步形态下学不到可迁移修法（W3 §5.13）。

完整数据、配对 CI、消融与失败归因见 [REPORT-W1.md](report/REPORT-W1.md)（基础设施与首轮策略）、[REPORT-W2.md](report/REPORT-W2.md)（四策略矩阵、等预算复核、强模型对照）、[REPORT-W3.md](report/REPORT-W3.md)（SFT / DPO / 采样诊断 / GRPO / Benchmark 生成 / 交付产物）。当前状态与待办见 [STATUS.md](STATUS.md)。

## 环境约束

默认 `local` 后端隔离靠：任务仓库复制到独立目录 + 独立 git 基线（可 diff 可 reset）+ 工具路径边界与禁读 glob + 隐藏测试始终在工作区外执行。原始任务目录只读使用，Agent 改动只落在副本。

不可信代码（AI 生成任务、外部仓库）必须用 `sandbox_backend: docker`：容器内禁网、根文件系统只读、工作区可写挂载、CPU/内存/PID 限额，镜像 `vare-sandbox:latest` 由 `docker/sandbox.Dockerfile` 构建。无 daemon 时显式报错，不降级。

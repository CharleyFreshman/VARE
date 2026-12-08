# VARE

Verifiable Agentic Reliability & Evaluation。W1 交付一个最小但完整、可复现、可评测的 LLM Coding Agent：模型通过工具调用搜索/读取/修改代码并在隔离工作区跑测试，全过程落轨迹，供后续 SFT/DPO/GRPO 使用。

当前进度见 [STATUS.md](STATUS.md)，周计划见 [PLAN.md](PLAN.md)。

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
python -m vare -c configs/nim.yaml evaluate --suite w2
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

## 运行

```bash
python -m vare doctor                          # 环境自检
python -m vare run --task task_001             # 单任务：沙箱 + Agent + 公开/隐藏验证
python -m vare run --task task_001 --keep      # 保留隔离工作区便于排查
python -m vare run --goal "修复 xxx" --path .   # 不进 benchmark 的自由任务
python -m vare run --task task_001 --mock s.json  # 用脚本化 MockModel 离线跑通（不耗 API）
python -m vare evaluate --suite w2             # 跑全量任务集并输出指标 + report.json
python -m vare evaluate --tasks task_001,task_003
pytest                                         # 单元测试 + 28 任务可解性校验
```

单任务流程：复制任务仓库到 `.vare_workspaces/<run_id>/repo` → git 基线提交 → Agent 在该副本内运行 → 采集 diff → 跑公开测试 → 跑隐藏测试（工作区外临时目录）→ 清理副本。

## Benchmark

`benchmark/manifest.json` 列出 `w2` 套件 28 个任务（W1 的 10 个 + W2 新增 18 个更难任务），每个任务目录包含：

```
benchmark/tasks/task_001/
  task.json        任务描述（作为 Agent 的目标）、难度、标签
  repo/            初始代码 + Agent 可见的公开测试
  hidden_tests/    隐藏验收测试（不复制进工作区）
  solution/        参考解，仅用于校验任务可解，Agent 不可见
```

覆盖类型：bug 修复、函数/类实现、数据处理、跨文件修改。`pytest tests/test_benchmark.py` 会验证每个任务初始公开测试失败、套用参考解后公开与隐藏测试全部通过。

W2 新增的 18 个任务（`task_011`–`task_028`）刻意提高难度，重点是：

| 类型 | 任务 |
| --- | --- |
| 跨文件连锁修改 | 011 页码基准、015 缓存 TTL + 键归一化、019 事件总线快照遍历、021 解析-校验-输出链路、024 配置优先级、026 邮箱/数量校验收敛、028 报表过滤+排序+格式 |
| 复杂依赖 / 图算法 | 013 拓扑排序 + 循环检测、022 区间合并、025 哈希连接（重复键笛卡尔积、空值、同名列）、027 订单状态机非法迁移 |
| 连续失败 / 可靠性 | 017 指数退避重试装饰器、023 线程安全批量计数器 |
| 需要精确规格实现 | 012 CSV 引号转义、016 模板默认值、018 加权中位数、020 LRU 缓存统计、014 闭包晚绑定 |

难度分布：medium 8 个、hard 10 个；隐藏测试覆盖规格边界（异常类型、顺序、行号、注入式 clock/sleep），公开测试只覆盖主路径。

## 目录

```
VARE/
  vare/
    config.py       统一配置与密钥读取
    cli.py          python -m vare 入口
    trace.py        JSONL 轨迹与终态快照
    agent/          模型适配器、四工具、Agent Loop
    runner/         任务schema、git 沙箱、pytest Verifier、任务编排
    evaluation/     指标汇总与报告
  benchmark/        manifest.json + 28 个任务
  configs/          default.yaml
  tests/            单元测试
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

## 基线结果

W1 基线（Nemotron 3.5 Lightning 30B A3B，NIM 免费额度）：10/10 成功，58 次工具调用 0 无效，117126 Token，平均 6.6 步 / 24.5s，费用 $0。明细、缺陷修复与失败分析见 [REPORT-W1.md](REPORT-W1.md)。

注意：成功率触顶 1.00 说明任务集偏易，不能用于区分策略差异；W2 需先补难度。

W2 补难度后实测（Nemotron 3.5 Lightning 30B A3B，免费额度，18 个新任务各跑 1 次）：**14 成功 / 4 失败 = 0.778**，失败任务为 015 缓存、016 模板默认值、021 链路、025 哈希连接（均为公开测试通过、隐藏测试未过）。任务集已不再是 1.00，但尚未压到 0.2–0.7 目标区间，见 [PLAN-W2.md](PLAN-W2.md)。

## 环境约束

本机未安装 Docker，隔离靠：任务仓库复制到独立目录 + 独立 git 基线（可 diff 可 reset）+ 工具路径边界与禁读 glob + 隐藏测试始终在工作区外执行。原始任务目录只读使用，Agent 改动只落在副本。

# VARE

Verifiable Agentic Reliability & Evaluation。W1 交付一个最小但完整、可复现、可评测的 LLM Coding Agent：模型通过工具调用搜索/读取/修改代码并在隔离工作区跑测试，全过程落轨迹，供后续 SFT/DPO/GRPO 使用。

当前进度见 [STATUS.md](STATUS.md)，周计划见 [PLAN.md](PLAN.md)。

## 安装

```bash
cd VARE
python -m pip install -e ".[dev]"    # 仅 pydantic + PyYAML + pytest，无 Agent 框架
```

不安装也能直接运行：在仓库根目录执行 `python -m vare ...`（包已在工作目录内）。本机依赖（pydantic 2.12.4 / PyYAML / pytest 9.1.1）已就绪时可跳过安装。

## 密钥与配置

配置在 `configs/default.yaml`，可用 `-c other.yaml` 或环境变量 `VARE_CONFIG` 指定别的文件。

**密钥不入配置文件**：YAML 里只写环境变量名，实际值从环境读取。

```bash
# Windows PowerShell
$env:VARE_API_KEY = "sk-..."

python -m vare doctor      # 打印生效配置与密钥是否就位，永不回显密钥
```

配置分层：`configs/default.yaml` → `-c/--config` 或 `$VARE_CONFIG` 覆盖 → 密钥仅环境变量。未覆盖字段自动回落到默认值。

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
| runner | benchmark_dir / workdir_root / logs_dir | 任务、工作区、日志位置 |

## 运行

```bash
python -m vare doctor                        # 环境自检
python -m vare run --task task_001           # 单任务（Day 3 起）
python -m vare evaluate --suite w1           # 任务集汇总（Day 5 起）
pytest                                       # 单元测试
```

## 目录

```
VARE/
  vare/
    config.py       统一配置与密钥读取
    cli.py          python -m vare 入口
    agent/          模型适配器、工具、Agent Loop（Day 2-3）
    runner/         沙箱工作区、pytest 执行与解析（Day 4）
    evaluation/     指标与汇总（Day 5-6）
  benchmark/        任务定义与 manifest（Day 5）
  configs/          default.yaml
  tests/            单元测试
  experiments/      实验配置快照与结果汇总
  logs/             JSONL 轨迹
```

## 实验记录规范

1. 每次运行产出唯一 run_id，目录 `logs/<run_id>/`：`trajectory.jsonl`（逐条消息与工具调用）、`result.json`（终态、指标）、`config.json`（生效配置快照，不含密钥）。
2. `experiments/<日期>-<实验名>/` 保存：固定模型版本与采样参数、任务集版本、预算、汇总指标、失败分类。
3. 失败运行同样保留，不覆盖、不删除；禁止以测试集调参，禁止伪造结果。
4. 结论必须能由 `logs/` + `experiments/` 复算；仅代码存在不算完成，须有实际运行证据。

## 环境约束

本机未安装 Docker，Day 4 隔离改用 `git worktree` + 受限子进程（超时、输出截断、路径白名单、原仓库只读），不修改原始仓库。

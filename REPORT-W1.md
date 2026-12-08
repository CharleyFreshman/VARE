# W1 实验报告

日期：2026-12-08　套件：`w1`　报告文件：`experiments/20261208-195845-w1/report.json`

## 1. 环境与配置

| 项 | 值 |
| --- | --- |
| 解释器 | Python 3.13.12（Anaconda） |
| 模型 | `nvidia/nemotron-3.5-lightning-30b-a3b`（NVIDIA NIM 免费额度） |
| 接入 | OpenAI 兼容 `/chat/completions`，`temperature=0`，`max_tokens=1024`，超时 60s，重试 2 次 |
| 预算 | `max_steps=24`、`token_budget=300000`、`wall_clock_s=900`、单测超时 300s |
| 隔离 | 任务仓库复制到 `.vare_workspaces/<run_id>/repo` + 独立 git 基线；隐藏测试在工作区外临时目录执行 |
| 费用 | 0（免费额度，`prompt/completion_usd_per_1m=0`） |

配置见 `configs/nim.yaml`，`python -m vare doctor` 可复现当日生效项。

## 2. 结果

| 任务 | 类型 | 成功 | 步数 | 工具调用 | Token | 墙钟 |
| --- | --- | --- | --- | --- | --- | --- |
| task_001 | bug 修复（运算符） | 是 | 6 | 5 | 9828 | 8.4s |
| task_002 | bug 修复（off-by-one） | 是 | 7 | 6 | 12183 | 15.9s |
| task_003 | 函数实现（回文） | 是 | 11 | 11 | 21843 | 143.1s |
| task_004 | 函数实现（词频 top-k） | 是 | 8 | 7 | 14326 | 14.2s |
| task_005 | 数据处理（分类汇总） | 是 | 6 | 5 | 10414 | 11.8s |
| task_006 | 跨文件（导入不一致） | 是 | 5 | 5 | 8711 | 10.1s |
| task_007 | bug 修复（除零） | 是 | 7 | 6 | 11851 | 8.2s |
| task_008 | 类实现（库存） | 是 | 6 | 5 | 11240 | 14.9s |
| task_009 | bug 修复（可变默认参数） | 是 | 5 | 4 | 8191 | 6.9s |
| task_010 | 跨文件（配置合并） | 是 | 5 | 4 | 8539 | 11.5s |

## 3. 指标

| 指标 | 值 |
| --- | --- |
| Task Success Rate | 1.00（10/10，公开测试与隐藏测试同时通过） |
| Public / Hidden Pass Rate | 1.00 / 1.00 |
| Tool Call Accuracy | 1.00（58 次调用，0 次无效） |
| Invalid Call Rate | 0.00 |
| 平均步数 / 平均工具调用 | 6.6 / 5.8 |
| 总 Token / 平均 Token | 117126 / 11712.6 |
| 平均墙钟 | 24.5s（中位数约 11.6s，task_003 的 143.1s 为 NIM 延迟抖动） |
| Success per 1M Tokens | 85.4 |
| 总费用 | $0.00 |

## 4. 基础设施缺陷与修复

1. **pytest 逃逸到宿主项目（严重）**：`run_tests` 未指定目标目录时，pytest 向上找到 `VARE/pyproject.toml` 的 `testpaths=tests`，把整个 VARE 测试套件拉进任务工作区执行。证据：修复前 task_005 单步耗时 732s、任务墙钟 751s。修复：始终显式传 `--rootdir=<工作区>` 与目标 `.`，并清除 `PYTEST_ADDOPTS`；修复后同一任务 11.8s。
2. **Windows 只读 git 对象导致清理失败**：`shutil.rmtree` 静默失败，工作区残留。修复：删除时对只读位 `chmod` 重试（`tests/test_sandbox.py::test_cleanup_and_keep`）。
3. **`__pycache__` 污染改动记录**：`changed_files` 出现 `.pyc`。修复：沙箱建基线前注入 `.gitignore`（`test_pycache_ignored_in_diff`）。
4. **模型请求超时放大**：初期 `timeout=120s × 重试 3` 使单步最坏 480s。修复：超时降到 60s、重试 2 次、并写入配置项 `model.max_retries`。
5. **实验产物误删（我方操作失误）**：早期清理脚本按 `glob` 首个 `report.json` 取保留集，误删了一批基线轨迹，已重置 `logs/` 与 `experiments/` 后重跑本节基线。教训：清理必须按显式报告路径取保留集，本次已改为显式参数。

## 5. 失败案例

**任务级失败 0 例**。这不是“系统已充分验证”，而是**任务集对当前模型过易**：10 个任务全部在 5–11 步内一次通过，成功率触顶 1.00，公开测试与隐藏测试均无一次失败。

风险与结论：

- 该基线无法区分 W2 的 Direct / Retry / Verifier / Recovery 差异——天花板效应会让所有策略都是 1.00。W2 必须先补难度（更长链路、跨多文件、需要理解既有测试意图的任务），或换更强模型做上限探测，否则配对实验没有信息量。
- 真正的失败信号来自基础设施而非模型：Defect 1 一度让单任务耗时从 11.8s 变成 751s，若不核查会误判为“模型慢”。W2 的失败归因里必须把基础设施故障与模型能力错误分开统计。

唯一保留的模型侧观察：task_003（回文，11 步）用了最多工具调用，且单次墙钟 143s，说明延迟方差来自服务端而非步数；做延迟对比实验至少需要 3 次重复。

## 6. 轨迹与隔离验证

- 10 条轨迹目录 `logs/<run_id>/` 各含 `trajectory.jsonl`、`result.json`、`config.json`，事件序列均为 `run_start → (assistant → tool)* → run_end`，assistant 事件 66 个、tool 事件 58 个，与 `report.json` 逐任务一致。
- `config.json` 只记录 `api_key_present`，不含密钥；`doctor` 与配置快照均已验证不回显密钥。
- 原始任务目录在整轮运行后内容不变（`tests/test_harness.py::test_source_repo_untouched`）；隐藏测试从未落入工作区（`tests/test_verifier.py::test_hidden_tests_never_land_in_workspace`）。

## 7. 复现方式

```bash
cd VARE
python -m vare doctor                                   # 确认模型与密钥就位
python -m vare -c configs/nim.yaml evaluate --suite w1   # 复跑本节基线
pytest                                                   # 108 项单测 + 10 任务可解性校验
```

单任务复现：`python -m vare -c configs/nim.yaml run --task task_003`。重复运行同一任务结果一致（task_001/task_007 二次运行仍为成功，步数在 5–7 间波动）。

## 8. 下一步（W2）

1. 扩充更硬的任务与多文件链路，先把成功率压到 0.2–0.7 区间，配对实验才有区分度。
2. Verifier 反馈驱动的 Retry、测试退化检测与 git rollback、失败重诊断。
3. 延迟与成本统计改为 3 次重复取中位数，隔离 NIM 免费档抖动。
4. 基础设施故障单独归类上报，不与模型能力失败混算。

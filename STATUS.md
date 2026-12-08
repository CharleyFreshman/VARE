# STATUS

**当前阶段**：W1 Day 3（Agent Loop）
**当前任务**：W1-05 实现 Model → Tool → Observation 循环与四类终止条件
**最近更新**：2026-12-08

## 已完成

### Day 1 环境与配置

- W1-01 仓库盘点：`RAG_NLP/` 仅 W7 需要；本机无 Docker；Python 3.13.12 / Git 2.50.1 可用
- W1-02 脚手架：`pyproject.toml`、`vare/` 包、`tests/`、`configs/default.yaml`、`.gitignore`
- 统一配置：模型/采样/Token 预算/成本预算/墙钟/最大步数/工具边界/runner 参数，Pydantic 校验
- 密钥分离：配置只存 `api_key_env`，缺失时报错可执行；`to_dict()`/`summary()` 只暴露 `api_key_present`
- CLI：`doctor` 可用，`run`/`evaluate` 占位并返回错误码

### Day 2 模型接口与工具

- `vare/agent/model.py`：`ModelClient` 直连 `${base_url}/chat/completions`，429/5xx/超时/网络错误指数退避重试，4xx 不重试；解析 tool_calls（JSON 参数非法时标记 `arguments_error` 而非崩溃）；`MockModel` 支持无密钥脚本化响应
- `vare/agent/schemas.py`：`Message`/`ToolCall`/`Usage`/`ModelResponse`
- `vare/agent/tools.py`：`Workspace` 边界（根目录锁定、`denied_globs`、大小与输出上限）+ 四工具
  - `search_files`：正则逐行搜索，`path:line: 内容`，条数上限
  - `read_file`：行窗口读取，带行号，二进制与大文件拦截
  - `edit_file`：精确匹配计数校验，`old_string=""` 仅用于新建文件，只读工作区拒绝写入
  - `run_tests`：工作区内运行 pytest，返回退出码与输出尾部，超时给部分输出
- `tool_definitions()` 输出 OpenAI function-calling schema；`run_tool()` 把所有失败转成 `ERROR:` 文本，保证循环不中断
- 依赖新增 `httpx>=0.27`（本机已有 0.28.1，未新装其它包）

## 测试结果

```
pytest  →  45 passed
```

覆盖：配置加载/覆盖/非法值/密钥不外泄、路径解析、成本换算、CLI 退出码；模型重试策略、4xx 不重试、坏 JSON 参数、空 choices、wire 格式往返；四工具的正常路径、越界路径、禁读 glob、二进制、只读拒绝、匹配歧义、测试失败退出码。

## 实验产物

- `logs/`（JSONL 轨迹，Day 3 起写入）
- `experiments/`（每次基线实验的配置快照与汇总）
- 当前无付费 API 调用，预算消耗 0

## 阻塞问题

- 无。真实模型调用需提供一个 OpenAI 兼容的 `base_url` + `VARE_API_KEY`（Day 6 基线必需；Day 3 可先用 `MockModel` 验证闭环）

## 下一步

1. `vare/agent/loop.py`：多轮工具调用、消息与观察回填
2. 四类终止：任务完成、`max_steps`、`wall_clock_s`、`token_budget`/`cost_budget_usd`
3. 异常路径：未知工具、参数非法、模型超时、上下文超长截断
4. 轨迹落盘 `logs/<run_id>/trajectory.jsonl` + `result.json`

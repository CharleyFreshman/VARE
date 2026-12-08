# STATUS

**当前阶段**：W1 Day 2（模型适配器与工具系统）
**当前任务**：W1-03 实现 OpenAI 兼容模型适配器
**最近更新**：2026-12-08

## 已完成

- W1-01 仓库盘点：`RAG_NLP/` 仅 W7 需要；本机无 Docker；Python 3.13.12 / Git 2.50.1 可用
- W1-02 脚手架：`pyproject.toml`、`vare/` 包、`tests/`、`configs/default.yaml`、`.gitignore`
- 统一配置：模型/采样/Token 预算/成本预算/墙钟/最大步数/工具边界/runner 参数，Pydantic 校验，报错信息可执行
- 密钥分离：配置只存 `api_key_env`，`api_key()` 从环境读取，缺失时给出明确提示；`to_dict()`/`summary()` 只暴露 `api_key_present`
- CLI：`doctor` 可用，`run`/`evaluate` 为占位并明确返回错误码

## 测试结果

```
pytest  →  14 passed
```

覆盖：默认配置加载、文件覆盖回落、缺失/非法配置报错、密钥读取与缺失、密钥不外泄、路径解析、成本换算、CLI 退出码。

## 实验产物

- `logs/`（JSONL 轨迹，Day 3 起写入）
- `experiments/`（每次基线实验的配置快照与汇总）
- 当前无付费 API 调用，预算消耗 0

## 阻塞问题

- 无。真实模型调用（Day 2 末 / Day 6）需要 OpenAI 兼容的 `base_url` + `VARE_API_KEY`；未提供前使用 mock 模型验证闭环

## 下一步

1. Day 2：`vare/agent/model.py` 适配器（httpx 直连 `/chat/completions`，重试与超时）
2. Day 2：`search_files`、`read_file`、`edit_file`、`run_tests` 四工具 + Pydantic 参数校验 + 路径/输出/时间限制
3. Day 2：每工具单元测试

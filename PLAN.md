# VARE W1 — 最小可验证 Coding Agent

目标：7 天内交付可运行、可复现、可评测的 Coding Agent，为后续 SFT/DPO/GRPO 提供统一执行环境与轨迹数据。
原则：最小实现、测试驱动、控制成本；不引入 Agent 框架，不做模型训练。

## Day 进度

| Day | 内容 | 验收 | 状态 |
| --- | --- | --- | --- |
| 1 | 仓库骨架、依赖、pytest、统一配置、STATUS 规范 | 环境一键安装，pytest 通过，配置与密钥分离 | 已完成 |
| 2 | OpenAI 兼容适配器 + search/read/edit/run_tests 四工具 + 参数校验 + 单测 | 结构化工具调用可正确执行并返回结果 | 已完成 |
| 3 | Agent Loop（Model→Tool→Observation）、多轮调用、四类终止、异常处理、轨迹保存 | 自主完成至少一个多步骤任务 | 未开始 |
| 4 | 任务隔离工作区、环境重置、差异记录、沙箱限制、pytest 解析、隐藏测试隔离 | 可重复运行，不污染原始仓库，隐藏测试不可见 | 未开始 |
| 5 | 10 个任务 + Task/Trajectory Schema + JSONL 日志与汇总 | 任务可初始化/运行/验证/重置，统计自动生成 | 未开始 |
| 6 | 固定配置跑基线，统计成功率、工具准确率、无效调用率、Token、延迟、成本 | 10 任务完整基线结果可复现 | 未开始 |
| 7 | 清理、补齐测试、全新环境复现、README/报告、提交 | 他人可按 README 复现全部结果 | 未开始 |

## 任务清单（对应 PLAN.md W1-01..09）

- [x] W1-01 检查现有仓库，列出可复用模块
- [x] W1-02 目录、配置、依赖与测试框架
- [x] W1-03 LLM 调用适配器（OpenAI 兼容）
- [x] W1-04 search/read/edit/execute 工具与参数校验
- [ ] W1-05 Agent Loop 及步数/超时/预算限制
- [ ] W1-06 隔离工作区、Git 重置、pytest 执行
- [ ] W1-07 JSONL 轨迹与 Token/时间/成本统计
- [ ] W1-08 10 个带独立验收测试的 Python 任务
- [ ] W1-09 端到端基线，保存成功与失败轨迹

## 环境事实（Day 1 探测）

- Python 3.13.12（`D:\ANACONDA\python.exe`），Git 2.50.1，pydantic 2.12.4、pytest 9.1.1、PyYAML 已就绪
- **本机无 Docker** → Day 4 沙箱使用 `git worktree` + 受限子进程（超时、输出截断、路径白名单、原仓库只读），隔离效果等价
- `RAG_NLP/` 存在，RAG 检索器留到 W7 复用，W1 不引入

## 统一命令

```
python -m vare doctor            # 检查配置与密钥状态
python -m vare run --task task_001
python -m vare evaluate --suite w1
pytest
```

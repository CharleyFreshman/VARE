# VARE W1 — 最小可验证 Coding Agent（已交付）

目标：7 天内交付可运行、可复现、可评测的 Coding Agent，为后续 SFT/DPO/GRPO 提供统一执行环境与轨迹数据。
原则：最小实现、测试驱动、控制成本；不引入 Agent 框架，不做模型训练。

状态以 [STATUS.md](STATUS.md) 与 [REPORT-W1.md](REPORT-W1.md) 为准，本文件只记录计划与验收口径。W2 计划见 [PLAN-W2.md](PLAN-W2.md)。

## Day 进度

| Day | 内容 | 验收 | 状态 |
| --- | --- | --- | --- |
| 1 | 仓库骨架、依赖、pytest、统一配置、STATUS 规范 | 环境一键安装，pytest 通过，配置与密钥分离 | 已完成 |
| 2 | OpenAI 兼容适配器 + search/read/edit/run_tests 四工具 + 参数校验 + 单测 | 结构化工具调用可正确执行并返回结果 | 已完成 |
| 3 | Agent Loop（Model→Tool→Observation）、多轮调用、四类终止、异常处理、轨迹保存 | 自主完成至少一个多步骤任务 | 已完成 |
| 4 | 任务隔离工作区、环境重置、差异记录、**受限执行环境**、pytest 解析、隐藏测试隔离 | 可重复运行，不污染原始仓库，隐藏测试不可见 | 已完成（受限隔离，见下） |
| 5 | 10 个任务 + Task/Trajectory Schema + JSONL 日志与汇总 | 任务可初始化/运行/验证/重置，统计自动生成 | 已完成 |
| 6 | 固定配置跑基线，统计成功率、工具准确率、无效调用率、Token、延迟、成本 | 10 任务完整基线结果可复现 | 已完成 |
| 7 | 清理、补齐测试、全新环境复现、README/报告、提交 | 他人可按 README 复现全部结果 | 已完成 |

## 任务清单（对应 PLAN.txt W1-01..09）

- [x] W1-01 检查现有仓库，列出可复用模块
- [x] W1-02 目录、配置、依赖与测试框架
- [x] W1-03 LLM 调用适配器（OpenAI 兼容）
- [x] W1-04 search/read/edit/execute 工具与参数校验
- [x] W1-05 Agent Loop 及步数/超时/预算限制
- [x] W1-06 隔离工作区、Git 重置、pytest 执行
- [x] W1-07 JSONL 轨迹与 Token/时间/成本统计
- [x] W1-08 10 个带独立验收测试的 Python 任务
- [x] W1-09 端到端基线，保存成功与失败轨迹

## Day 4 隔离能力的准确定位

当前是**受限执行环境，不是安全沙箱**：

- 有效防护：任务仓库复制到独立目录、独立 git 基线（可 diff / reset）、工具路径锁定在副本内、`denied_globs` 禁读、隐藏测试在工作区外执行、子进程超时与输出截断。
- **没有**：内核级文件系统隔离、网络隔离、系统调用过滤、CPU/内存限额。
- 适用边界：仅在运行**自有受控任务代码**时够用。执行不可信代码前必须补容器或等效的权限隔离（P0，见 W2 计划）。

## 环境事实

- Python 3.13.12（`D:\ANACONDA\python.exe`），Git 2.50.1，pydantic 2.12.4、httpx 0.28.1、pytest 9.1.1、PyYAML 已就绪
- **Docker CLI 目前不在 PATH**（`docker --version` 报找不到命令）；若需容器隔离，先确认安装位置并加入 PATH
- `RAG_NLP/` 存在，RAG 检索器留到 W7 复用，W1 不引入

## 统一命令

```
python -m vare doctor                              # 检查配置与密钥状态
python -m vare -c configs/nim.yaml run --task task_001
python -m vare -c configs/nim.yaml evaluate --suite w1
pytest
```

"""四组策略：direct / retry / verifier / recovery。

- direct：单轮，Agent 自修自验。
- retry：失败即重置到基线重跑，最多 max_rounds 轮，纯重采样不给反馈。
- verifier：每轮结束跑公开测试，把失败摘要回灌给 Agent 在同一工作区续修。
- recovery：verifier + 最佳快照跟踪；公开通过数下降视为退化，回滚到最佳快照并重诊断。
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from vare.agent.loop import AgentLoop
from vare.agent.tools import Workspace, truncate
from vare.config import STRATEGIES, Config
from vare.runner.sandbox import Sandbox
from vare.runner.task import Task
from vare.runner.verifier import VerificationResult, Verifier

RESET_EACH_ROUND = {"retry"}
FEEDBACK = {"verifier", "recovery"}
TRACK_BEST = {"recovery"}
FEEDBACK_CHARS = 2000

FEEDBACK_TMPL = (
    "\n\n【验证反馈】上一轮修改后公开测试仍未通过：{passed} passed / {failed} failed。\n"
    "失败用例：{failed_tests}\n输出摘要：\n{output}\n"
    "请先定位根因再改，不要重复上一轮失败的做法。"
)
ROLLBACK_TMPL = (
    "\n\n【恢复提示】上一轮改动使公开测试通过数从 {best} 降到 {now}，已回滚到最佳快照。"
    "请先跑测试确认当前状态，再基于现状重新诊断。"
)


class StrategyResult(BaseModel):
    strategy: str
    rounds: int = 1
    rolled_back: bool = False
    stop_reason: str = ""
    steps: int = 0
    tool_calls: int = 0
    invalid_tool_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    wall_clock_s: float = 0.0
    final_content: str = ""
    error: str | None = None
    public: VerificationResult | None = None


def _feedback(public: VerificationResult) -> str:
    return FEEDBACK_TMPL.format(
        passed=public.summary.passed,
        failed=public.summary.failed + public.summary.errors,
        failed_tests=", ".join(public.summary.failed_tests) or "（未解析到用例名）",
        output=truncate(public.output, FEEDBACK_CHARS, "tail"),
    )


def execute(
    cfg: Config,
    task: Task,
    sandbox: Sandbox,
    verifier: Verifier,
    model: Any,
    workspace: Workspace,
    strategy: str = "direct",
    max_rounds: int = 1,
) -> StrategyResult:
    if strategy not in STRATEGIES:
        raise ValueError(f"未知策略: {strategy}，可选 {', '.join(STRATEGIES)}")
    total_rounds = 1 if strategy == "direct" else max(1, max_rounds)
    out = StrategyResult(strategy=strategy)
    best_passed = -1
    best_sha = sandbox.baseline_sha
    goal = task.description

    for round_no in range(1, total_rounds + 1):
        if round_no > 1 and strategy in RESET_EACH_ROUND:
            sandbox.reset()
        log_id = sandbox.workdir.name if round_no == 1 else f"{sandbox.workdir.name}-r{round_no}"
        result = AgentLoop(cfg, model, workspace).run(goal, task_id=task.id, run_id=log_id)
        out.rounds = round_no
        out.steps += result.steps
        out.tool_calls += result.tool_calls
        out.invalid_tool_calls += result.invalid_tool_calls
        out.prompt_tokens += result.usage.prompt_tokens
        out.completion_tokens += result.usage.completion_tokens
        out.total_tokens += result.usage.total_tokens
        out.cost_usd = round(out.cost_usd + result.cost_usd, 6)
        out.wall_clock_s = round(out.wall_clock_s + result.wall_clock_s, 3)
        out.stop_reason = result.stop_reason
        out.final_content = result.final_content
        out.error = result.error

        if strategy == "direct":
            break

        public = verifier.run_public(sandbox.repo)
        out.public = public
        if public.ok:
            break

        passed = public.summary.passed
        if round_no == total_rounds:
            if strategy in TRACK_BEST and best_passed > passed:
                sandbox.rollback(best_sha)
                out.rolled_back = True
                out.public = None  # 回滚后需重验
            break

        if strategy in TRACK_BEST:
            if passed > best_passed:
                best_passed = passed
                best_sha = sandbox.commit(f"round{round_no}-best")
                goal = task.description + _feedback(public)
            else:
                sandbox.rollback(best_sha)
                out.rolled_back = True
                out.public = None
                goal = task.description + ROLLBACK_TMPL.format(best=best_passed, now=passed)
        elif strategy in FEEDBACK:
            goal = task.description + _feedback(public)

    return out


__all__ = ["StrategyResult", "execute"]

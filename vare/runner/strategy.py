"""四组策略：direct / retry / verifier / recovery。

- direct：单轮，Agent 自修自验。
- retry：失败即重置到基线重跑，最多 max_rounds 轮，纯重采样不给反馈。
- verifier：每轮结束跑公开测试，把失败摘要回灌给 Agent 在同一工作区续修。
- recovery：verifier + 最佳快照跟踪；公开通过数下降视为退化，回滚到最佳快照并重诊断。
"""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, Field

from vare.agent.loop import AgentLoop, Budget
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
    memory_ids: list[str] = Field(default_factory=list)
    memory_tokens: int = 0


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
    memory: Any | None = None,
) -> StrategyResult:
    if strategy not in STRATEGIES:
        raise ValueError(f"未知策略: {strategy}，可选 {', '.join(STRATEGIES)}")
    total_rounds = 1 if strategy == "direct" else max(1, max_rounds)
    out = StrategyResult(strategy=strategy)
    best_passed = -1
    best_sha = sandbox.baseline_sha
    base_goal = task.description + cfg.agent.goal_suffix
    goal = base_goal
    prev_sig: tuple | None = None
    memory_block = ""
    if memory is not None and getattr(memory, "enabled", False):
        usage = memory.retrieve(task.description, task_family=(task.tags[0] if task.tags else ""))
        memory_block = usage.block
        out.memory_ids = list(usage.memory_ids)
        out.memory_tokens = usage.injected_tokens

    for round_no in range(1, total_rounds + 1):
        # 总预算 = 单轮预算：各轮共享同一份额度，已消耗的从下一轮扣减
        budget = Budget(
            steps_left=max(0, cfg.agent.max_steps - out.steps),
            tokens_left=max(0, cfg.agent.token_budget - out.total_tokens),
            wall_s_left=max(0.0, cfg.agent.wall_clock_s - out.wall_clock_s),
            cost_left=max(0.0, cfg.agent.cost_budget_usd - out.cost_usd),
        )
        if budget.steps_left <= 0 or budget.tokens_left <= 0 or budget.wall_s_left <= 0:
            break
        if round_no > 1 and strategy in RESET_EACH_ROUND:
            sandbox.reset()
        log_id = sandbox.workdir.name if round_no == 1 else f"{sandbox.workdir.name}-r{round_no}"
        result = AgentLoop(cfg, model, workspace).run(
            goal, task_id=task.id, run_id=log_id, budget=budget, memory_block=memory_block
        )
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

        t_verify = time.monotonic()
        public = verifier.run_public(sandbox.repo)
        out.wall_clock_s = round(out.wall_clock_s + (time.monotonic() - t_verify), 3)
        out.public = public
        if public.ok:
            break

        # 无进展终止：与上一轮通过数和失败用例集合完全相同，提前停
        sig = (public.summary.passed, tuple(sorted(public.summary.failed_tests)))
        if prev_sig is not None and sig == prev_sig:
            break
        prev_sig = sig

        passed = public.summary.passed
        last_round = round_no == total_rounds
        if strategy in TRACK_BEST:
            if passed > best_passed:
                best_passed = passed
                if not last_round:
                    best_sha = sandbox.commit(f"round{round_no}-best")
                goal = base_goal + _feedback(public)
            elif passed < best_passed:
                # 只有通过数严格下降才回滚；持平说明改动无害，保留并更新快照
                t_restore = time.monotonic()
                sandbox.rollback(best_sha)
                out.rolled_back = True
                out.public = None
                if last_round:
                    out.public = verifier.run_public(sandbox.repo)
                out.wall_clock_s = round(out.wall_clock_s + (time.monotonic() - t_restore), 3)
                goal = base_goal + ROLLBACK_TMPL.format(best=best_passed, now=passed)
            else:
                if not last_round:
                    best_sha = sandbox.commit(f"round{round_no}-tie")
                goal = base_goal + _feedback(public)
            if last_round:
                break
        elif strategy in FEEDBACK:
            goal = base_goal + _feedback(public)

    return out


__all__ = ["StrategyResult", "execute"]

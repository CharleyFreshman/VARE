"""任务执行编排：初始化 → Agent 运行 → 公开/隐藏验证 → 差异记录 → 重置。"""

from __future__ import annotations

import time
import uuid
from typing import Any, Callable, Sequence

from vare.agent.model import ModelClient
from vare.agent.tools import Workspace
from vare.config import Config
from vare.evaluation.metrics import SuiteReport, TaskOutcome, build_report
from vare.runner.sandbox import Sandbox
from vare.runner.strategy import execute as execute_strategy
from vare.runner.task import Task, TaskError, list_tasks, select_tasks
from vare.runner.verifier import Verifier

ModelFactory = Callable[[], Any]


def _close(model: Any) -> None:
    closer = getattr(model, "close", None)
    if callable(closer):
        closer()


def run_task(
    cfg: Config,
    task: Task,
    model: Any | None = None,
    keep: bool = False,
    run_id: str | None = None,
    strategy: str = "direct",
    max_rounds: int | None = None,
    memory: Any | None = None,
) -> TaskOutcome:
    run_id = run_id or f"{task.id}-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:4]}"
    owns_model = model is None
    model = model or ModelClient(cfg)
    sandbox = Sandbox.create(
        cfg.resolve(cfg.runner.workdir_root),
        task.id,
        task.repo_dir,
        run_id=run_id,
        keep=keep or cfg.runner.keep_workspaces,
    )
    verifier = Verifier(cfg)
    try:
        workspace = Workspace.from_config(cfg, sandbox.repo)
        result = execute_strategy(
            cfg,
            task,
            sandbox,
            verifier,
            model,
            workspace,
            strategy=strategy,
            max_rounds=max_rounds or cfg.runner.max_rounds,
            memory=memory,
        )
        diff = sandbox.diff()
        changed = sandbox.changed_files()
        # 策略已在轮内验过且工作区未回滚时复用结果，避免重复跑 pytest
        public = result.public or verifier.run_public(sandbox.repo)
        hidden = verifier.run_hidden(task.hidden_dir, sandbox.repo)
        if memory is not None and getattr(memory, "enabled", False):
            success = public.ok and hidden.ok
            memory.observe(
                cfg.resolve(cfg.runner.logs_dir) / run_id,
                outcome={
                    "success": success,
                    "public_ok": public.ok,
                    "hidden_ok": hidden.ok,
                },
                task_family=(task.tags[0] if task.tags else ""),
                changed_files=changed,
            )
            on_outcome = getattr(memory, "on_outcome", None)
            if callable(on_outcome) and result.memory_ids:
                on_outcome(list(result.memory_ids), success)
    finally:
        if owns_model:
            _close(model)
        sandbox.cleanup()

    token_overrun = max(0, result.total_tokens - cfg.agent.token_budget)
    wall_overrun = max(0.0, result.wall_clock_s - cfg.agent.wall_clock_s)
    return TaskOutcome(
        task_id=task.id,
        run_id=run_id,
        strategy=result.strategy,
        rounds=result.rounds,
        rolled_back=result.rolled_back,
        budget_steps_ceiling=cfg.agent.max_steps,
        budget_tokens_ceiling=cfg.agent.token_budget,
        budget_wall_clock_s_ceiling=cfg.agent.wall_clock_s,
        budget_tokens_overrun=token_overrun,
        budget_wall_clock_s_overrun=round(wall_overrun, 3),
        success=public.ok and hidden.ok,
        public_ok=public.ok,
        hidden_ok=hidden.ok,
        stop_reason=result.stop_reason,
        steps=result.steps,
        tool_calls=result.tool_calls,
        invalid_tool_calls=result.invalid_tool_calls,
        prompt_tokens=result.prompt_tokens,
        completion_tokens=result.completion_tokens,
        total_tokens=result.total_tokens,
        cost_usd=result.cost_usd,
        wall_clock_s=result.wall_clock_s,
        public_passed=public.summary.passed,
        public_failed=public.summary.failed + public.summary.errors,
        hidden_passed=hidden.summary.passed,
        hidden_failed=hidden.summary.failed + hidden.summary.errors,
        changed_files=changed,
        diff_lines=len(diff.splitlines()),
        error=result.error,
    )


def run_suite(
    cfg: Config,
    suite: str = "w1",
    task_ids: Sequence[str] | None = None,
    model_factory: ModelFactory | None = None,
    keep: bool = False,
    on_result: Callable[[TaskOutcome], None] | None = None,
    levels: set[str] | None = None,
    smoke: bool = False,
    strategy: str = "direct",
    repeat: int = 1,
    max_rounds: int | None = None,
    memory: Any | None = None,
    model_error_retries: int = 0,
) -> SuiteReport:
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    available = list_tasks(benchmark)
    if task_ids:
        unknown = [tid for tid in task_ids if tid not in available]
        if unknown:
            raise TaskError(f"未知任务: {', '.join(unknown)}，可用: {', '.join(available)}")
        ids = list(task_ids)
    else:
        ids = select_tasks(benchmark, levels=levels, smoke=smoke)
    if not ids:
        raise TaskError(f"{benchmark / 'tasks'} 下没有任务")

    factory = model_factory or (lambda: ModelClient(cfg))
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S")
    outcomes: list[TaskOutcome] = []
    for task_id in ids:
        task = Task.load(benchmark / "tasks" / task_id)
        for _ in range(max(1, repeat)):
            attempt = 0
            while True:
                model = None
                try:
                    model = factory()
                    outcome = run_task(
                        cfg,
                        task,
                        model=model,
                        keep=keep,
                        strategy=strategy,
                        max_rounds=max_rounds,
                        memory=memory,
                    )
                except Exception as exc:  # 单任务异常只记失败，不中断整批
                    outcome = TaskOutcome(
                        task_id=task_id,
                        run_id=f"{task_id}-{time.strftime('%Y%m%d-%H%M%S')}-err",
                        strategy=strategy,
                        stop_reason="harness_error",
                        success=False,
                        budget_steps_ceiling=cfg.agent.max_steps,
                        budget_tokens_ceiling=cfg.agent.token_budget,
                        budget_wall_clock_s_ceiling=cfg.agent.wall_clock_s,
                        error=f"{type(exc).__name__}: {exc}",
                    )
                finally:
                    _close(model)
                if outcome.stop_reason == "model_error" and attempt < model_error_retries:
                    attempt += 1
                    continue
                break
            outcomes.append(outcome)
            if on_result:
                on_result(outcome)
    return build_report(
        suite=suite,
        model=cfg.model.name,
        started_at=started_at,
        finished_at=time.strftime("%Y-%m-%dT%H:%M:%S"),
        outcomes=outcomes,
        strategy=strategy,
        repeat=repeat,
    )

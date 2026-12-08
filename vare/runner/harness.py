"""任务执行编排：初始化 → Agent 运行 → 公开/隐藏验证 → 差异记录 → 重置。"""

from __future__ import annotations

import time
import uuid
from typing import Any, Callable, Sequence

from vare.agent.loop import AgentLoop
from vare.agent.model import ModelClient
from vare.agent.tools import Workspace
from vare.config import Config
from vare.evaluation.metrics import SuiteReport, TaskOutcome, build_report
from vare.runner.sandbox import Sandbox
from vare.runner.task import Task, TaskError, list_tasks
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
        result = AgentLoop(cfg, model, workspace).run(task.description, task_id=task.id, run_id=run_id)
        diff = sandbox.diff()
        changed = sandbox.changed_files()
        public = verifier.run_public(sandbox.repo)
        hidden = verifier.run_hidden(task.hidden_dir, sandbox.repo)
    finally:
        if owns_model:
            _close(model)
        sandbox.cleanup()

    return TaskOutcome(
        task_id=task.id,
        run_id=result.run_id,
        success=public.ok and hidden.ok,
        public_ok=public.ok,
        hidden_ok=hidden.ok,
        stop_reason=result.stop_reason,
        steps=result.steps,
        tool_calls=result.tool_calls,
        invalid_tool_calls=result.invalid_tool_calls,
        prompt_tokens=result.usage.prompt_tokens,
        completion_tokens=result.usage.completion_tokens,
        total_tokens=result.usage.total_tokens,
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
) -> SuiteReport:
    benchmark = cfg.resolve(cfg.runner.benchmark_dir)
    available = list_tasks(benchmark)
    if task_ids:
        unknown = [tid for tid in task_ids if tid not in available]
        if unknown:
            raise TaskError(f"未知任务: {', '.join(unknown)}，可用: {', '.join(available)}")
        ids = list(task_ids)
    else:
        ids = available
    if not ids:
        raise TaskError(f"{benchmark / 'tasks'} 下没有任务")

    factory = model_factory or (lambda: ModelClient(cfg))
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S")
    outcomes: list[TaskOutcome] = []
    for task_id in ids:
        task = Task.load(benchmark / "tasks" / task_id)
        model = factory()
        try:
            outcome = run_task(cfg, task, model=model, keep=keep)
        finally:
            _close(model)
        outcomes.append(outcome)
        if on_result:
            on_result(outcome)
    return build_report(
        suite=suite,
        model=cfg.model.name,
        started_at=started_at,
        finished_at=time.strftime("%Y-%m-%dT%H:%M:%S"),
        outcomes=outcomes,
    )

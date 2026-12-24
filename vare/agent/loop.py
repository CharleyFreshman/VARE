"""Agent Loop：Model → Tool → Observation，四类硬性终止，全程落轨迹。"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Sequence

from pydantic import BaseModel, Field

from vare.agent.model import MockModel, ModelError
from vare.agent.schemas import Message, ModelResponse, ToolCall, Usage, as_tool_message
from vare.agent.tools import Workspace, run_tool, tool_definitions, truncate
from vare.config import Config
from vare.trace import Trajectory

DEFAULT_SYSTEM_PROMPT = (
    "你是代码修复智能体，在给定工作区内自主定位并修复问题。\n"
    "规则：\n"
    "1. 先 search_files 定位，再 read_file 确认原文，改动前必须读过该文件。\n"
    "2. 用 edit_file 做最小修改，old_string 必须与文件内容精确一致且唯一。\n"
    "3. 修改后必须 run_tests 验证；失败则根据输出继续修，不要重复同样的失败改法。\n"
    "4. 工具报错时读懂 ERROR 内容再调整，不要原样重试。\n"
    "5. 完成或确认无法推进时，直接给出简短结论：改了什么、验证结果如何，不再调用工具。"
)


class Budget(BaseModel):
    """跨轮共享的剩余预算：多轮策略每轮开始前由策略层扣减已消耗。"""

    steps_left: int = Field(default=10**9, ge=0)
    tokens_left: int = Field(default=10**9, ge=0)
    wall_s_left: float = Field(default=10**9, ge=0)
    cost_left: float = Field(default=10**9, ge=0)


class AgentResult(BaseModel):
    run_id: str
    task_id: str | None = None
    stop_reason: str
    completed: bool = False
    steps: int = 0
    tool_calls: int = 0
    invalid_tool_calls: int = 0
    final_content: str = ""
    usage: Usage = Field(default_factory=Usage)
    cost_usd: float = 0.0
    wall_clock_s: float = 0.0
    model: str = ""
    error: str | None = None


class AgentLoop:
    def __init__(
        self,
        cfg: Config,
        model: Any,
        workspace: Workspace,
        log_dir: Path | None = None,
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
    ) -> None:
        self.cfg = cfg
        self.model = model
        self.workspace = workspace
        self.log_dir = Path(log_dir) if log_dir else cfg.resolve(cfg.runner.logs_dir)
        self.system_prompt = system_prompt
        self.tools = tool_definitions()

    def run(
        self,
        goal: str,
        task_id: str | None = None,
        run_id: str | None = None,
        budget: Budget | None = None,
        memory_block: str = "",
    ) -> AgentResult:
        run_id = run_id or f"{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
        tracer = Trajectory(self.log_dir / run_id / "trajectory.jsonl", run_id)
        tracer.write_config(
            {
                "run_id": run_id,
                "task_id": task_id,
                "goal": goal,
                "config": self.cfg.to_dict(),
            }
        )
        tracer.write(
            {
                "type": "run_start",
                "run_id": run_id,
                "task_id": task_id,
                "goal": goal,
                "model": self.cfg.model.name,
                "workspace": str(self.workspace.root),
                "max_steps": self.cfg.agent.max_steps,
                "system_prompt": self.system_prompt,
                "memory_chars": len(memory_block),
            }
        )
        user_content = f"{memory_block}\n\n{goal}" if memory_block else goal
        messages: list[Message] = [
            Message(role="system", content=self.system_prompt),
            Message(role="user", content=user_content),
        ]
        usage = Usage()
        cost = 0.0
        steps = tool_call_count = invalid = 0
        stop_reason, error, final = "max_steps", None, ""
        started = time.monotonic()

        try:
            steps_cap = self.cfg.agent.max_steps
            token_cap = self.cfg.agent.token_budget
            wall_cap = self.cfg.agent.wall_clock_s
            cost_cap = self.cfg.agent.cost_budget_usd
            if budget is not None:
                steps_cap = min(steps_cap, budget.steps_left)
                token_cap = min(token_cap, budget.tokens_left)
                wall_cap = min(wall_cap, budget.wall_s_left)
                cost_cap = min(cost_cap, budget.cost_left)
            for step in range(1, steps_cap + 1):
                if time.monotonic() - started > wall_cap:
                    stop_reason = "wall_clock"
                    break
                if usage.total_tokens >= token_cap:
                    stop_reason = "token_budget"
                    break
                if cost >= cost_cap:
                    stop_reason = "cost_budget"
                    break

                steps = step
                try:
                    response = self.model.chat(
                        messages, tools=self.tools, max_retries=self.cfg.model.max_retries
                    )
                except ModelError as exc:
                    stop_reason, error = "model_error", str(exc)
                    break
                except Exception as exc:  # 模型实现或传输层未预期异常
                    stop_reason, error = "error", f"{type(exc).__name__}: {exc}"
                    break

                usage = Usage(
                    prompt_tokens=usage.prompt_tokens + response.usage.prompt_tokens,
                    completion_tokens=usage.completion_tokens + response.usage.completion_tokens,
                    total_tokens=usage.total_tokens + response.usage.total_tokens,
                )
                cost += self.cfg.cost_usd(
                    response.usage.prompt_tokens, response.usage.completion_tokens
                )
                messages.append(response.message)
                tracer.write(
                    {
                        "type": "assistant",
                        "step": step,
                        "content": response.message.content,
                        "tool_calls": [c.model_dump() for c in response.message.tool_calls],
                        "usage": response.usage.model_dump(),
                        "model_response_id": response.response_id,
                        "latency_s": response.latency_s,
                    }
                )

                if not response.message.tool_calls:
                    if not (response.message.content or "").strip():
                        # 空回复不算完成：回灌提示继续，由 max_steps 兜底
                        tracer.write({"type": "empty_response", "step": step})
                        messages.append(
                            Message(
                                role="user",
                                content="（上一条回复为空）请直接给出结论，或继续调用工具。",
                            )
                        )
                        continue
                    stop_reason = "completed"
                    final = response.message.content or ""
                    break

                for call in response.message.tool_calls:
                    tool_call_count += 1
                    if call.arguments_error:
                        observation = f"ERROR: {call.arguments_error}"
                    else:
                        observation = run_tool(self.workspace, call.name, call.arguments)
                    if observation.startswith("ERROR:"):
                        invalid += 1
                    observation = truncate(
                        observation, self.cfg.agent.max_output_chars, "tail"
                    )
                    messages.append(as_tool_message(call.id, call.name, observation))
                    tracer.write(
                        {
                            "type": "tool",
                            "step": step,
                            "name": call.name,
                            "arguments": call.arguments,
                            "observation": observation,
                            "ok": not observation.startswith("ERROR:"),
                        }
                    )
        finally:
            result = AgentResult(
                run_id=run_id,
                task_id=task_id,
                stop_reason=stop_reason,
                completed=stop_reason == "completed",
                steps=steps,
                tool_calls=tool_call_count,
                invalid_tool_calls=invalid,
                final_content=final,
                usage=usage,
                cost_usd=round(cost, 6),
                wall_clock_s=round(time.monotonic() - started, 3),
                model=self.cfg.model.name,
                error=error,
            )
            tracer.write({"type": "run_end", **result.model_dump()})
            tracer.write_result(result.model_dump())
            tracer.close()
        return result


def bundle_to_messages(items: Sequence[dict[str, Any]]) -> list[ModelResponse]:
    """把 JSON 脚本转成 MockModel 可用的响应序列。"""
    out = []
    for item in items:
        calls = [
            ToolCall(
                id=f"call_{idx}",
                name=str(tc["name"]),
                arguments=dict(tc.get("arguments") or {}),
                raw_arguments=json.dumps(tc.get("arguments") or {}, ensure_ascii=False),
            )
            for idx, tc in enumerate(item.get("tool_calls") or [])
        ]
        out.append(
            ModelResponse(message=Message(role="assistant", content=item.get("content"), tool_calls=calls))
        )
    return out


def load_mock_script(path: Path) -> MockModel:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("mock 脚本必须是 JSON 数组")
    return MockModel(bundle_to_messages(data))

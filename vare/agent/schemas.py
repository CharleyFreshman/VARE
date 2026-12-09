"""消息与工具调用的统一数据结构（OpenAI 兼容）。"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant", "tool"]


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    raw_arguments: str = ""
    arguments_error: str | None = None


class Message(BaseModel):
    role: Role
    content: str | None = None
    tool_calls: list[ToolCall] = Field(default_factory=list)
    tool_call_id: str | None = None
    name: str | None = None


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ModelResponse(BaseModel):
    message: Message
    usage: Usage = Field(default_factory=Usage)
    latency_s: float = 0.0
    model: str = ""
    response_id: str = ""


def as_tool_message(call_id: str, name: str, content: str) -> Message:
    return Message(role="tool", tool_call_id=call_id, name=name, content=content)

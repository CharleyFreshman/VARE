"""OpenAI 兼容模型适配器：一次 chat 调用，含重试、超时、用量统计。"""

from __future__ import annotations

import json
import time
from typing import Any, Sequence

import httpx

from vare.agent.schemas import Message, ModelResponse, ToolCall, Usage
from vare.config import Config

RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504}
MAX_BACKOFF_S = 60.0
RATE_LIMIT_BASE_S = 4.0


def _rate_limit_delay(resp: httpx.Response, attempt: int) -> float:
    """429 优先按 Retry-After 等待，没给就指数退避，上限 60s。"""
    raw = resp.headers.get("retry-after", "").strip()
    if raw:
        try:
            return min(MAX_BACKOFF_S, max(1.0, float(raw)))
        except ValueError:
            pass
    return min(MAX_BACKOFF_S, RATE_LIMIT_BASE_S * (2**attempt))


class ModelError(RuntimeError):
    """模型调用失败（网络、协议或返回结构异常）。"""


def to_wire(message: Message) -> dict[str, Any]:
    if message.role == "tool":
        return {
            "role": "tool",
            "tool_call_id": message.tool_call_id,
            "content": message.content or "",
        }
    if message.role == "assistant" and message.tool_calls:
        return {
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.name,
                        "arguments": call.raw_arguments or json.dumps(call.arguments),
                    },
                }
                for call in message.tool_calls
            ],
        }
    return {"role": message.role, "content": message.content or ""}


def parse_tool_call(raw: dict[str, Any]) -> ToolCall:
    fn = raw.get("function") or {}
    text = fn.get("arguments") or ""
    args: dict[str, Any] = {}
    error: str | None = None
    if text.strip():
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            error = f"arguments 不是合法 JSON: {exc}"
        else:
            if isinstance(parsed, dict):
                args = parsed
            else:
                error = f"arguments 必须是 JSON 对象，收到 {type(parsed).__name__}"
    return ToolCall(
        id=str(raw.get("id") or f"call_{abs(hash(text)) % 10**8}"),
        name=str(fn.get("name") or ""),
        arguments=args,
        raw_arguments=text,
        arguments_error=error,
    )


class ModelClient:
    """真实模型客户端。密钥从配置指定的环境变量读取。"""

    def __init__(
        self,
        cfg: Config,
        api_key: str | None = None,
        transport: httpx.BaseTransport | None = None,
        backoff_s: float = 0.2,
    ) -> None:
        self.cfg = cfg
        key = api_key or cfg.api_key()
        self._url = cfg.model.base_url.rstrip("/") + "/chat/completions"
        self._backoff_s = backoff_s
        self._http = httpx.Client(
            timeout=cfg.model.timeout_s,
            transport=transport,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "ModelClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def build_payload(
        self, messages: Sequence[Message], tools: Sequence[dict[str, Any]] | None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.cfg.model.name,
            "messages": [to_wire(m) for m in messages],
            "temperature": self.cfg.model.temperature,
            "max_tokens": self.cfg.model.max_tokens,
        }
        if tools:
            payload["tools"] = list(tools)
            payload["tool_choice"] = "auto"
        return payload

    def chat(
        self,
        messages: Sequence[Message],
        tools: Sequence[dict[str, Any]] | None = None,
        max_retries: int = 3,
    ) -> ModelResponse:
        payload = self.build_payload(messages, tools)
        start = time.perf_counter()
        data = self._post_with_retry(payload, max_retries)
        return self._parse(data, time.perf_counter() - start)

    def _post_with_retry(self, payload: dict[str, Any], max_retries: int) -> dict[str, Any]:
        last_error = ""
        for attempt in range(max_retries + 1):
            delay = self._backoff_s * (2**attempt)
            try:
                resp = self._http.post(self._url, json=payload)
            except httpx.TimeoutException as exc:
                last_error = f"请求超时({self.cfg.model.timeout_s}s): {exc}"
            except httpx.HTTPError as exc:
                last_error = f"网络错误: {type(exc).__name__}: {exc}"
            else:
                if resp.status_code in RETRY_STATUS:
                    last_error = f"HTTP {resp.status_code}: {resp.text[:500]}"
                    if resp.status_code == 429:
                        delay = max(delay, _rate_limit_delay(resp, attempt))
                elif resp.status_code >= 400:
                    raise ModelError(f"HTTP {resp.status_code}: {resp.text[:500]}")
                else:
                    try:
                        return resp.json()
                    except ValueError as exc:
                        raise ModelError(f"响应不是合法 JSON: {resp.text[:500]}") from exc
            if attempt < max_retries:
                time.sleep(delay)
        raise ModelError(f"模型调用失败（已重试 {max_retries} 次）: {last_error}")

    def _parse(self, data: dict[str, Any], latency_s: float) -> ModelResponse:
        choices = data.get("choices") or []
        if not choices:
            raise ModelError(f"响应缺少 choices: {json.dumps(data)[:500]}")
        raw_msg = choices[0].get("message") or {}
        usage_raw = data.get("usage") or {}
        message = Message(
            role="assistant",
            content=raw_msg.get("content"),
            tool_calls=[parse_tool_call(tc) for tc in raw_msg.get("tool_calls") or []],
        )
        usage = Usage(
            prompt_tokens=int(usage_raw.get("prompt_tokens") or 0),
            completion_tokens=int(usage_raw.get("completion_tokens") or 0),
            total_tokens=int(usage_raw.get("total_tokens") or 0),
        )
        return ModelResponse(
            message=message,
            usage=usage,
            latency_s=round(latency_s, 4),
            model=str(data.get("model") or self.cfg.model.name),
            response_id=str(data.get("id") or ""),
        )


class MockModel:
    """脚本化模型：按顺序吐预设响应，用于无密钥测试与离线闭环验证。"""

    def __init__(self, responses: Sequence[ModelResponse | Message | str]) -> None:
        self._script = list(responses)
        self.calls: list[list[Message]] = []

    def chat(
        self,
        messages: Sequence[Message],
        tools: Sequence[dict[str, Any]] | None = None,
        max_retries: int = 0,
    ) -> ModelResponse:
        self.calls.append(list(messages))
        if not self._script:
            raise ModelError("MockModel 脚本已耗尽")
        item = self._script.pop(0)
        if isinstance(item, ModelResponse):
            return item
        if isinstance(item, str):
            item = Message(role="assistant", content=item)
        return ModelResponse(message=item)

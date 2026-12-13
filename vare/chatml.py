"""OpenAI 消息 ↔ Qwen chat template 的消息规范化。

推理服务（vare/serve.py）与 SFT 编码（vare/train/sft.py）共用这一层，
避免训练时把 `arguments` 当字符串二次转义、推理时却按 dict 渲染。
"""

from __future__ import annotations

import json
from typing import Any, Sequence

CALL_KEYS = {"name", "arguments", "parameters"}


def arguments_to_dict(raw: Any) -> dict[str, Any]:
    """Qwen 模板用 `arguments | tojson` 渲染，字符串会被转义成字面量，必须先转 dict。"""
    if isinstance(raw, dict):
        return raw
    text = "" if raw is None else str(raw)
    try:
        parsed = json.loads(text or "{}")
    except json.JSONDecodeError:
        return {"_raw": text}
    return parsed if isinstance(parsed, dict) else {"_value": parsed}


def openai_to_hf(messages: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for msg in messages:
        item: dict[str, Any] = {"role": msg.get("role", ""), "content": msg.get("content") or ""}
        calls = msg.get("tool_calls") or []
        if calls:
            item["tool_calls"] = [
                {
                    "type": "function",
                    "function": {
                        "name": (call.get("function") or {}).get("name") or "",
                        "arguments": arguments_to_dict((call.get("function") or {}).get("arguments")),
                    },
                }
                for call in calls
            ]
        out.append(item)
    return out

"""OpenAI 兼容的本地推理服务：transformers + 可选 LoRA，供 Base/SFT 配对评测。

HTTP 只用标准库；torch/transformers/peft 启动时才导入，--dry-run 在无 GPU 机器上也能跑。
    python -m vare.serve --port 8021 [--adapter adapters/qwen25-coder-1.5b-sft]
"""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Sequence

from vare.train.sft import HF_MODEL

TOOL_CALL_RE = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)
FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)
CALL_KEYS = {"name", "arguments", "parameters"}


def _arguments_to_dict(raw: Any) -> dict[str, Any]:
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
                        "arguments": _arguments_to_dict((call.get("function") or {}).get("arguments")),
                    },
                }
                for call in calls
            ]
        out.append(item)
    return out


def _load(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def _as_call(obj: Any, allowed: set[str] | None) -> dict[str, Any] | None:
    """只认声明过的工具名，避免把正文里的代码块当成调用。"""
    if not isinstance(obj, dict) or not isinstance(obj.get("name"), str) or not obj["name"]:
        return None
    if allowed is not None and obj["name"] not in allowed:
        return None
    extra = set(obj) - CALL_KEYS
    if extra:
        return None
    args = obj.get("arguments", obj.get("parameters", {}))
    return {
        "id": "",
        "type": "function",
        "function": {
            "name": obj["name"],
            "arguments": args if isinstance(args, str) else json.dumps(args, ensure_ascii=False),
        },
    }


def _iter_bare_objects(text: str):
    """扫出文本里顶层的 JSON 对象（允许连续多行），返回 (span, obj)。"""
    decoder = json.JSONDecoder()
    index, size = 0, len(text)
    while index < size:
        if text[index] == "{" and (index == 0 or text[index - 1] in "\n\r\t {[,:"):
            try:
                obj, end = decoder.raw_decode(text, index)
            except json.JSONDecodeError:
                index += 1
                continue
            if isinstance(obj, dict):
                yield (index, end), obj
                index = end
                continue
        index += 1


def parse_tool_calls(text: str, allowed: set[str] | None = None) -> tuple[str, list[dict[str, Any]]]:
    """拆工具调用：`<tool_call>{...}</tool_call>` 必认，```json 代码块与裸 JSON 按声明工具名认。

    小模型常把 {"name", "arguments"} 写在 json 代码块里，甚至直接裸写在开头；只有名字在
    allowed 里且不含多余字段才算调用，非法块原样留在正文。裸 JSON 仅在整段文本以 `{` 开头
    且没有任何可识别调用时启用，避免把正文里的示例当调用。
    """
    blocks: list[tuple[tuple[int, int], Any, set[str] | None]] = []
    for match in TOOL_CALL_RE.finditer(text):
        blocks.append((match.span(), _load(match.group(1)), None))
    if allowed:
        for match in FENCE_RE.finditer(text):
            blocks.append((match.span(), _load(match.group(1)), allowed))
    blocks.sort(key=lambda item: item[0])

    found: list[tuple[tuple[int, int], dict[str, Any]]] = []
    for span, obj, names in blocks:
        call = _as_call(obj, names)
        if call is not None:
            found.append((span, call))

    if not found and allowed and text.lstrip().startswith("{"):
        for span, obj in _iter_bare_objects(text):
            call = _as_call(obj, allowed)
            if call is not None:
                found.append((span, call))
        found.sort(key=lambda item: item[0])

    calls: list[dict[str, Any]] = []
    for index, (_, call) in enumerate(found):
        call["id"] = f"call_{index}"
        calls.append(call)

    content = text
    for start, end in reversed([span for span, _ in found]):
        content = content[:start] + content[end:]
    return content.strip(), calls


def render_prompt(
    tokenizer: Any, messages: Sequence[dict[str, Any]], tools: Sequence[dict[str, Any]] | None = None
) -> str:
    kwargs: dict[str, Any] = {"tokenize": False, "add_generation_prompt": True}
    if tools:
        kwargs["tools"] = list(tools)
    return tokenizer.apply_chat_template(openai_to_hf(messages), **kwargs)


def build_response(
    model: str,
    text: str,
    prompt_tokens: int,
    completion_tokens: int,
    allowed: set[str] | None = None,
) -> dict[str, Any]:
    content, calls = parse_tool_calls(text, allowed)
    message: dict[str, Any] = {"role": "assistant", "content": content if content or not calls else None}
    if calls:
        message["tool_calls"] = calls
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": message,
                "finish_reason": "tool_calls" if calls else "stop",
            }
        ],
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        },
    }


class HFEngine:
    """单卡串行推理。生成超参只取请求里的 temperature/max_tokens，与 VARE 客户端一致。"""

    def __init__(
        self,
        model_name: str = HF_MODEL,
        adapter: str = "",
        device: str = "cuda",
        max_new_tokens: int = 1024,
    ) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.name = f"{model_name}+{Path(adapter).name}" if adapter else model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        dtype = torch.bfloat16 if device.startswith("cuda") else torch.float32
        model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype, device_map=device)
        if adapter:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, adapter)
        self.model = model.eval()
        self.max_new_tokens = max_new_tokens
        stops = {self.tokenizer.eos_token_id, self.tokenizer.convert_tokens_to_ids("<|im_end|>")}
        self.stop_ids = [int(x) for x in stops if isinstance(x, int) and x >= 0]
        self.pad_id = self.tokenizer.pad_token_id if self.tokenizer.pad_token_id is not None else self.stop_ids[0]

    def generate(self, payload: dict[str, Any]) -> dict[str, Any]:
        tools = payload.get("tools") or []
        text = render_prompt(self.tokenizer, payload.get("messages") or [], tools)
        allowed = {
            str((item.get("function") or {}).get("name") or "") for item in tools
        } or None
        inputs = self.tokenizer(text, return_tensors="pt").to(self.model.device)
        n_prompt = int(inputs["input_ids"].shape[1])
        temperature = float(payload.get("temperature") or 0.0)
        kwargs: dict[str, Any] = {
            "max_new_tokens": int(payload.get("max_tokens") or self.max_new_tokens),
            "eos_token_id": self.stop_ids,
            "pad_token_id": self.pad_id,
        }
        if temperature > 0:
            kwargs.update(do_sample=True, temperature=temperature, top_p=1.0)
        with self._torch.no_grad():
            out = self.model.generate(**inputs, **kwargs)
        new_ids = out[0][n_prompt:]
        reply = self.tokenizer.decode(new_ids, skip_special_tokens=True)
        return build_response(self.name, reply, n_prompt, int(new_ids.shape[0]), allowed)


class ChatServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], engine: Any) -> None:
        super().__init__(address, _Handler)
        self.engine = engine
        self.lock = threading.Lock()


class _Handler(BaseHTTPRequestHandler):
    server: ChatServer
    protocol_version = "HTTP/1.1"  # 保持长连接：Agent 会连续发多次请求，HTTP/1.0 每次断开会偶发连接重置

    def do_GET(self) -> None:
        path = self.path.rstrip("/")
        if path.endswith("/health"):
            self._send({"status": "ok", "model": getattr(self.server.engine, "name", "")})
        elif path.endswith("/models"):
            self._send({"object": "list", "data": [{"id": getattr(self.server.engine, "name", "local"), "object": "model"}]})
        else:
            self._send({"error": "not found"}, 404)

    def do_POST(self) -> None:
        if not self.path.rstrip("/").endswith("/chat/completions"):
            self._send({"error": "not found"}, 404)
            return
        try:
            length = int(self.headers.get("content-length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
        except ValueError as exc:
            self._send({"error": f"bad request: {exc}"}, 400)
            return
        if not isinstance(payload, dict):
            self._send({"error": "payload 必须是 JSON 对象"}, 400)
            return
        try:
            with self.server.lock:
                body = self.server.engine.generate(payload)
        except Exception as exc:  # 单次生成失败不能打死服务
            self._send({"error": f"{type(exc).__name__}: {exc}"}, 500)
            return
        self._send(body)

    def _send(self, body: dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, fmt: str, *args: Any) -> None:
        return


def selfcheck() -> dict[str, Any]:
    """不加载权重，检查消息转换与工具调用解析。"""
    messages = [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "修好 add"},
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.py"}'}}
            ],
        },
        {"role": "tool", "tool_call_id": "c1", "content": "def add(a,b): return a-b"},
        {"role": "assistant", "content": "已修复"},
    ]
    hf = openai_to_hf(messages)
    content, calls = parse_tool_calls(
        '<tool_call>\n{"name": "read_file", "arguments": {"path": "b.py"}}\n</tool_call>\ndone'
    )
    fenced, fenced_calls = parse_tool_calls(
        '先看文件\n```json\n{"name": "read_file", "arguments": {"path": "a.py"}}\n```', {"read_file"}
    )
    return {
        "roles": [m["role"] for m in hf],
        "arguments_is_dict": isinstance(hf[2]["tool_calls"][0]["function"]["arguments"], dict),
        "parsed_calls": len(calls),
        "parsed_name": calls[0]["function"]["name"] if calls else "",
        "content": content,
        "fenced_calls": len(fenced_calls),
        "fenced_content": fenced,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vare.serve", description="本地 OpenAI 兼容推理服务")
    parser.add_argument("--model", default=HF_MODEL)
    parser.add_argument("--adapter", default="", help="LoRA adapter 目录，留空用基座")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8021)
    parser.add_argument("--device", default="cuda", help="cuda / cuda:0 / cpu")
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    parser.add_argument("--dry-run", action="store_true", help="只做消息转换自检，不加载权重")
    args = parser.parse_args(argv)

    if args.dry_run:
        print(json.dumps(selfcheck(), ensure_ascii=False, indent=2))
        return 0

    engine = HFEngine(args.model, args.adapter, args.device, args.max_new_tokens)
    server = ChatServer((args.host, args.port), engine)
    print(f"serving {engine.name} on http://{args.host}:{args.port}/v1", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

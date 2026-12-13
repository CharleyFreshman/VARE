import json
import threading

import httpx
import pytest

from vare.agent.model import ModelClient
from vare.agent.schemas import Message
from vare.agent.tools import tool_definitions
from vare.config import Config
from vare.serve import (
    ChatServer,
    build_response,
    openai_to_hf,
    parse_tool_calls,
    render_prompt,
    selfcheck,
)

MESSAGES = [
    {"role": "system", "content": "你是编程助手"},
    {"role": "user", "content": "修好 add"},
    {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {"id": "call_1", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.py"}'}}
        ],
    },
    {"role": "tool", "tool_call_id": "call_1", "content": "def add(a,b): return a-b"},
]


class FakeTokenizer:
    def __init__(self) -> None:
        self.seen: list[dict] = []

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False, tools=None):
        self.seen.append(
            {"messages": messages, "tools": tools, "tokenize": tokenize, "add_generation_prompt": add_generation_prompt}
        )
        return "PROMPT"


def test_openai_to_hf_turns_arguments_into_dict():
    hf = openai_to_hf(MESSAGES)
    assert [m["role"] for m in hf] == ["system", "user", "assistant", "tool"]
    assert hf[2]["tool_calls"][0]["function"]["arguments"] == {"path": "a.py"}
    assert hf[2]["tool_calls"][0]["function"]["name"] == "read_file"
    assert hf[1]["content"] == "修好 add"


def test_openai_to_hf_tolerates_bad_arguments():
    hf = openai_to_hf(
        [{"role": "assistant", "content": None, "tool_calls": [{"function": {"name": "x", "arguments": "{bad"}}]}]
    )
    assert hf[0]["content"] == ""
    assert hf[0]["tool_calls"][0]["function"]["arguments"] == {"_raw": "{bad"}


def test_render_prompt_passes_tools_and_generation_flag():
    tok = FakeTokenizer()
    assert render_prompt(tok, MESSAGES, tool_definitions()) == "PROMPT"
    seen = tok.seen[0]
    assert seen["add_generation_prompt"] is True
    assert seen["tokenize"] is False
    assert seen["tools"][0]["type"] == "function"
    assert seen["messages"][2]["tool_calls"][0]["function"]["arguments"] == {"path": "a.py"}


def test_parse_single_tool_call():
    content, calls = parse_tool_calls('<tool_call>\n{"name": "read_file", "arguments": {"path": "b.py"}}\n</tool_call>')
    assert content == ""
    assert calls[0]["function"] == {"name": "read_file", "arguments": '{"path": "b.py"}'}
    assert calls[0]["id"] == "call_0"


def test_parse_multiple_calls_with_nested_arguments():
    text = (
        '<tool_call>\n{"name": "run_shell", "arguments": {"cmd": "pytest -q", "env": {"A": "1"}}}\n</tool_call>\n'
        "先跑测试\n"
        '<tool_call>\n{"name": "read_file", "arguments": {"path": "a.py"}}\n</tool_call>'
    )
    content, calls = parse_tool_calls(text)
    assert [c["function"]["name"] for c in calls] == ["run_shell", "read_file"]
    assert json.loads(calls[0]["function"]["arguments"])["env"] == {"A": "1"}
    assert content == "先跑测试"


def test_parse_keeps_invalid_block_as_content():
    text = '<tool_call>\n{not json}\n</tool_call>'
    content, calls = parse_tool_calls(text)
    assert calls == []
    assert content == text


def test_parse_bare_json_calls():
    text = (
        '{"name": "search_files", "arguments": "{\\"pattern\\": \\"def add\\", \\"path\\": \\".\\"}"}\n'
        '{"name": "read_file", "arguments": {"path": "a.py"}}'
    )
    content, calls = parse_tool_calls(text, {"search_files", "read_file"})
    assert [c["function"]["name"] for c in calls] == ["search_files", "read_file"]
    assert json.loads(calls[0]["function"]["arguments"])["pattern"] == "def add"
    assert content == ""


def test_parse_bare_json_needs_leading_brace_and_known_name():
    prose = '思路：{"name": "read_file", "arguments": {"path": "a.py"}}'
    assert parse_tool_calls(prose, {"read_file"})[1] == []
    unknown = '{"name": "rm_rf", "arguments": {}}'
    assert parse_tool_calls(unknown, {"read_file"})[1] == []


def test_parse_tolerates_raw_newlines_in_arguments():
    text = (
        '<tool_call>\n{"name": "edit_file", "arguments": {"path": "a.py",'
        ' "new_string": "def add(a, b):\n    return a + b"}}\n</tool_call>'
    )
    _, calls = parse_tool_calls(text)
    assert calls[0]["function"]["name"] == "edit_file"
    assert json.loads(calls[0]["function"]["arguments"])["new_string"] == "def add(a, b):\n    return a + b"


def test_parse_plain_answer_has_no_calls():
    content, calls = parse_tool_calls("已修复 add 函数")
    assert content == "已修复 add 函数"
    assert calls == []


def test_build_response_shape():
    body = build_response("local", '<tool_call>\n{"name": "read_file", "arguments": {"path": "a.py"}}\n</tool_call>', 11, 7)
    choice = body["choices"][0]
    assert body["object"] == "chat.completion"
    assert choice["finish_reason"] == "tool_calls"
    assert choice["message"]["content"] is None
    assert body["usage"] == {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18}
    plain = build_response("local", "done", 3, 2)
    assert plain["choices"][0]["message"]["content"] == "done"
    assert plain["choices"][0]["finish_reason"] == "stop"


class FakeEngine:
    name = "fake-local"

    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.payloads: list[dict] = []

    def generate(self, payload: dict) -> dict:
        self.payloads.append(payload)
        return build_response(self.name, self.reply, 12, 5)


@pytest.fixture
def served():
    engine = FakeEngine('<tool_call>\n{"name": "read_file", "arguments": {"path": "a.py"}}\n</tool_call>')
    server = ChatServer(("127.0.0.1", 0), engine)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1", engine
    finally:
        server.shutdown()
        server.server_close()


def test_http_roundtrip_with_tools(served):
    base_url, engine = served
    with httpx.Client(timeout=10) as client:
        health = client.get(base_url + "/health")
        assert health.status_code == 200
        assert health.json()["model"] == "fake-local"
        resp = client.post(
            base_url + "/chat/completions",
            json={"model": "fake-local", "messages": MESSAGES, "temperature": 0.0, "max_tokens": 64, "tools": tool_definitions()},
        )
    assert resp.status_code == 200
    assert resp.json()["choices"][0]["message"]["tool_calls"][0]["function"]["name"] == "read_file"
    assert engine.payloads[0]["tools"]
    assert engine.payloads[0]["max_tokens"] == 64


def test_http_rejects_bad_payload(served):
    base_url, _ = served
    with httpx.Client(timeout=10) as client:
        bad = client.post(base_url + "/chat/completions", content=b"{oops", headers={"content-type": "application/json"})
        missing = client.post(base_url + "/unknown", json={})
    assert bad.status_code == 400
    assert missing.status_code == 404


def test_vare_client_talks_to_server(served):
    base_url, _ = served
    cfg = Config()
    cfg.model.base_url = base_url
    cfg.model.name = "fake-local"
    with ModelClient(cfg, api_key="local") as client:
        response = client.chat(
            [Message(role="system", content="sys"), Message(role="user", content="修好 add")],
            tools=tool_definitions(),
        )
    assert response.message.tool_calls[0].name == "read_file"
    assert response.message.tool_calls[0].arguments == {"path": "a.py"}
    assert response.message.tool_calls[0].arguments_error is None
    assert response.usage.total_tokens == 17


def test_parse_fenced_json_block_for_declared_tool():
    text = '先看下实现\n```json\n{"name": "read_file", "arguments": {"path": "a.py"}}\n```\n然后改'
    content, calls = parse_tool_calls(text, {"read_file", "search_files"})
    assert [c["function"]["name"] for c in calls] == ["read_file"]
    assert calls[0]["function"]["arguments"] == '{"path": "a.py"}'
    assert content == "先看下实现\n\n然后改"


def test_parse_ignores_fenced_json_for_unknown_tool():
    text = '```json\n{"name": "os.system", "arguments": {"cmd": "rm -rf /"}}\n```'
    content, calls = parse_tool_calls(text, {"read_file"})
    assert calls == []
    assert content == text


def test_parse_ignores_fence_without_declared_tools():
    text = '```json\n{"name": "read_file", "arguments": {}}\n```'
    assert parse_tool_calls(text)[1] == []
    assert parse_tool_calls(text, set())[1] == []


def test_parse_ignores_fence_with_extra_keys():
    text = '```json\n{"name": "read_file", "arguments": {}, "note": 1}\n```'
    assert parse_tool_calls(text, {"read_file"})[1] == []


def test_parse_keeps_strict_block_even_for_unknown_tool():
    text = '<tool_call>\n{"name": "no_such_tool", "arguments": {}}\n</tool_call>'
    content, calls = parse_tool_calls(text, {"read_file"})
    assert calls[0]["function"]["name"] == "no_such_tool"
    assert content == ""


def test_selfcheck_is_torch_free():
    info = selfcheck()
    assert info["arguments_is_dict"] is True
    assert info["roles"] == ["system", "user", "assistant", "tool", "assistant"]
    assert info["parsed_calls"] == 1
    assert info["content"] == "done"
    assert info["fenced_calls"] == 1
    assert info["fenced_content"] == "先看文件"

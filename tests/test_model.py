import httpx
import pytest

from vare.agent.model import MockModel, ModelClient, ModelError, parse_tool_call, to_wire
from vare.agent.schemas import Message, ToolCall
from vare.config import Config

TOOL_PAYLOAD = {
    "model": "test-model",
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": "先读文件",
                "tool_calls": [
                    {
                        "id": "c1",
                        "type": "function",
                        "function": {"name": "read_file", "arguments": '{"path": "a.py"}'},
                    }
                ],
            }
        }
    ],
    "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
}


def make_client(handler, **kwargs):
    cfg = Config()
    cfg.model.name = "test-model"
    return ModelClient(cfg, api_key="k-test", transport=httpx.MockTransport(handler), **kwargs)


def test_chat_parses_tool_calls_and_usage():
    client = make_client(lambda request: httpx.Response(200, json=TOOL_PAYLOAD))
    resp = client.chat([Message(role="user", content="hi")], tools=[{"type": "function"}])
    assert resp.message.content == "先读文件"
    call = resp.message.tool_calls[0]
    assert call.name == "read_file" and call.arguments == {"path": "a.py"}
    assert resp.usage.total_tokens == 15
    assert resp.latency_s >= 0


def test_payload_carries_config_and_tools():
    seen = {}

    def handler(request):
        import json

        seen.update(json.loads(request.content))
        return httpx.Response(200, json=TOOL_PAYLOAD)

    cfg = Config()
    cfg.model.name = "test-model"
    cfg.model.temperature = 0.3
    client = ModelClient(cfg, api_key="k", transport=httpx.MockTransport(handler))
    client.chat([Message(role="user", content="go")], tools=[{"type": "function"}])
    assert seen["model"] == "test-model"
    assert seen["temperature"] == 0.3
    assert seen["tool_choice"] == "auto"
    assert seen["messages"][0]["role"] == "user"


def test_retry_then_success():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(500, text="boom")
        return httpx.Response(200, json=TOOL_PAYLOAD)

    client = make_client(handler, backoff_s=0)
    resp = client.chat([Message(role="user", content="hi")], max_retries=2)
    assert resp.message.role == "assistant"
    assert calls["n"] == 2


def test_gives_up_after_retries():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(503, text="down")

    client = make_client(handler, backoff_s=0)
    with pytest.raises(ModelError, match="已重试"):
        client.chat([Message(role="user", content="hi")], max_retries=1)
    assert calls["n"] == 2


def test_429_honors_retry_after(monkeypatch):
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(429, headers={"retry-after": "2"}, text="slow down")
        return httpx.Response(200, json=TOOL_PAYLOAD)

    sleeps: list[float] = []
    monkeypatch.setattr("vare.agent.model.time.sleep", sleeps.append)
    client = make_client(handler, backoff_s=0)
    resp = client.chat([Message(role="user", content="hi")], max_retries=1)
    assert resp.message.role == "assistant"
    assert calls["n"] == 2 and sleeps == [2.0]


def test_429_without_retry_after_backs_off(monkeypatch):
    def handler(request):
        return httpx.Response(429, text="slow down")

    sleeps: list[float] = []
    monkeypatch.setattr("vare.agent.model.time.sleep", sleeps.append)
    client = make_client(handler, backoff_s=0)
    with pytest.raises(ModelError, match="429"):
        client.chat([Message(role="user", content="hi")], max_retries=1)
    assert sleeps == [4.0]


def test_client_error_not_retried():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(400, text="bad request")

    client = make_client(handler, backoff_s=0)
    with pytest.raises(ModelError, match="HTTP 400"):
        client.chat([Message(role="user", content="hi")], max_retries=3)
    assert calls["n"] == 1


def test_network_error_retried_then_fails():
    def handler(request):
        raise httpx.ConnectError("no route")

    client = make_client(handler, backoff_s=0)
    with pytest.raises(ModelError, match="网络错误"):
        client.chat([Message(role="user", content="hi")], max_retries=1)


def test_missing_choices_raises():
    client = make_client(lambda request: httpx.Response(200, json={"choices": []}))
    with pytest.raises(ModelError, match="缺少 choices"):
        client.chat([Message(role="user", content="hi")])


def test_bad_arguments_json_flagged():
    call = parse_tool_call({"id": "c9", "function": {"name": "read_file", "arguments": "{bad"}})
    assert call.arguments == {}
    assert call.arguments_error and "JSON" in call.arguments_error


def test_non_object_arguments_flagged():
    call = parse_tool_call({"function": {"name": "x", "arguments": "[1,2]"}})
    assert call.arguments_error and "JSON 对象" in call.arguments_error


def test_to_wire_roundtrip_assistant_tool_call():
    msg = Message(
        role="assistant",
        content=None,
        tool_calls=[ToolCall(id="c1", name="read_file", arguments={"path": "a.py"})],
    )
    wire = to_wire(msg)
    assert wire["tool_calls"][0]["function"]["name"] == "read_file"
    assert wire["content"] == ""


def test_mock_model_scripted():
    model = MockModel(["第一步", Message(role="assistant", content="第二步")])
    assert model.chat([]).message.content == "第一步"
    assert model.chat([]).message.content == "第二步"
    with pytest.raises(ModelError, match="脚本已耗尽"):
        model.chat([])

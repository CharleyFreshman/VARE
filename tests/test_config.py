import json

import pytest
import yaml

from vare.config import DEFAULT_CONFIG_PATH, Config, ConfigError


def test_default_config_loads():
    cfg = Config.load()
    assert cfg.source == str(DEFAULT_CONFIG_PATH)
    assert cfg.agent.max_steps >= 1
    assert cfg.agent.token_budget >= 1
    assert cfg.model.api_key_env == "VARE_API_KEY"
    assert cfg.tools.allow_write is True


def test_cli_config_overridden_by_file(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text(
        yaml.safe_dump({"agent": {"max_steps": 7}, "model": {"name": "m-test"}}),
        encoding="utf-8",
    )
    cfg = Config.load(path)
    assert cfg.agent.max_steps == 7
    assert cfg.model.name == "m-test"
    # 未覆盖的字段回落到默认值
    assert cfg.runner.benchmark_dir == Config().runner.benchmark_dir


def test_missing_config_file_raises(tmp_path):
    with pytest.raises(ConfigError, match="不存在"):
        Config.load(tmp_path / "nope.yaml")


def test_invalid_value_raises(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text(yaml.safe_dump({"agent": {"max_steps": 0}}), encoding="utf-8")
    with pytest.raises(ConfigError, match="校验失败"):
        Config.load(path)


def test_api_key_from_env(monkeypatch):
    monkeypatch.setenv("VARE_API_KEY", "sk-test-123")
    cfg = Config.load()
    assert cfg.api_key() == "sk-test-123"


def test_api_key_missing_raises(monkeypatch):
    monkeypatch.delenv("VARE_API_KEY", raising=False)
    cfg = Config.load()
    assert cfg.api_key(required=False) is None
    with pytest.raises(ConfigError, match="缺少模型密钥"):
        cfg.api_key()


def test_secret_never_serialized(monkeypatch):
    monkeypatch.setenv("VARE_API_KEY", "sk-super-secret")
    cfg = Config.load()
    dumped = json.dumps(cfg.to_dict(), ensure_ascii=False)
    assert "sk-super-secret" not in dumped
    assert cfg.to_dict()["model"]["api_key_present"] is True
    assert "sk-super-secret" not in json.dumps(cfg.summary(), ensure_ascii=False)


def test_resolve_relative_path():
    cfg = Config()
    assert cfg.resolve("logs").is_absolute()
    assert cfg.resolve("logs").parent == cfg.root_dir


def test_cost_calculation():
    cfg = Config()
    cfg.model.prompt_usd_per_1m = 0.15
    cfg.model.completion_usd_per_1m = 0.60
    cost = cfg.cost_usd(1_000_000, 1_000_000)
    assert cost == pytest.approx(0.75)

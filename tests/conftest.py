import pytest

from vare.config import Config


@pytest.fixture
def cfg_factory():
    def _make(**agent_overrides):
        cfg = Config()
        cfg.agent.max_steps = 6
        for key, value in agent_overrides.items():
            setattr(cfg.agent, key, value)
        return cfg

    return _make

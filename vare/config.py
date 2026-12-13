"""统一配置：模型、预算、超时、工具边界。密钥只存环境变量，不进配置文件。"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = ROOT / "configs" / "default.yaml"

STRATEGIES = ("direct", "retry", "verifier", "recovery")
SANDBOX_BACKENDS = ("local", "docker")


class ConfigError(RuntimeError):
    """配置或密钥缺失/非法。"""


class ModelConfig(BaseModel):
    name: str = "gpt-4o-mini"
    base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "VARE_API_KEY"
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, ge=1)
    timeout_s: float = Field(default=60.0, gt=0)
    max_retries: int = Field(default=3, ge=0)
    prompt_usd_per_1m: float = Field(default=0.0, ge=0)
    completion_usd_per_1m: float = Field(default=0.0, ge=0)

    @field_validator("api_key_env")
    @classmethod
    def _check_env_name(cls, v: str) -> str:
        if not v.isidentifier():
            raise ValueError(f"api_key_env 不是合法环境变量名: {v!r}")
        return v


class AgentConfig(BaseModel):
    max_steps: int = Field(default=30, ge=1)
    token_budget: int = Field(default=200_000, ge=1)
    cost_budget_usd: float = Field(default=1.0, gt=0)
    wall_clock_s: float = Field(default=600.0, gt=0)
    max_output_chars: int = Field(default=8000, ge=100)
    goal_suffix: str = ""


class ToolsConfig(BaseModel):
    root: str = "."
    max_file_chars: int = Field(default=200_000, ge=100)
    max_search_results: int = Field(default=50, ge=1)
    max_output_chars: int = Field(default=8000, ge=100)
    shell_timeout_s: float = Field(default=120.0, gt=0)
    allow_write: bool = True
    denied_globs: list[str] = Field(
        default_factory=lambda: ["**/hidden_tests/**", "**/solution*", ".git/**"]
    )


class RunnerConfig(BaseModel):
    python: str = ""  # 留空则用当前解释器（sys.executable），跨机器无需改配置
    pytest_args: list[str] = Field(default_factory=lambda: ["-q"])
    test_timeout_s: float = Field(default=300.0, gt=0)
    benchmark_dir: str = "benchmark"
    workdir_root: str = ".vare_workspaces"
    logs_dir: str = "logs"
    experiments_dir: str = "experiments"
    keep_workspaces: bool = False
    strategy: str = "direct"
    max_rounds: int = Field(default=3, ge=1)
    repeat: int = Field(default=1, ge=1)
    sandbox_backend: str = "local"
    docker_image: str = "vare-sandbox:latest"
    docker_cpus: float = Field(default=2.0, gt=0)
    docker_memory: str = "1g"
    docker_pids_limit: int = Field(default=256, ge=16)
    docker_user: str = ""  # 留空用镜像默认用户

    @field_validator("strategy")
    @classmethod
    def _check_strategy(cls, v: str) -> str:
        if v not in STRATEGIES:
            raise ValueError(f"未知策略: {v!r}，可选 {', '.join(STRATEGIES)}")
        return v

    @field_validator("sandbox_backend")
    @classmethod
    def _check_backend(cls, v: str) -> str:
        if v not in SANDBOX_BACKENDS:
            raise ValueError(f"未知执行后端: {v!r}，可选 {', '.join(SANDBOX_BACKENDS)}")
        return v



class Config(BaseModel):
    model: ModelConfig = Field(default_factory=ModelConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    tools: ToolsConfig = Field(default_factory=ToolsConfig)
    runner: RunnerConfig = Field(default_factory=RunnerConfig)
    source: str = "defaults"

    @classmethod
    def load(cls, path: str | Path | None = None) -> "Config":
        """按优先级取配置：显式 path > 环境变量 VARE_CONFIG > configs/default.yaml。"""
        explicit = path or os.environ.get("VARE_CONFIG") or None
        cfg_path = Path(explicit) if explicit else DEFAULT_CONFIG_PATH
        if not cfg_path.exists():
            raise ConfigError(f"配置文件不存在: {cfg_path}")
        try:
            raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            raise ConfigError(f"配置文件解析失败: {cfg_path}: {exc}") from exc
        if not isinstance(raw, dict):
            raise ConfigError(f"配置文件顶层必须是映射: {cfg_path}")
        try:
            cfg = cls(**raw)
        except ValidationError as exc:
            raise ConfigError(f"配置校验失败: {cfg_path}\n{exc}") from exc
        cfg.source = str(cfg_path)
        return cfg

    @property
    def root_dir(self) -> Path:
        return ROOT

    def resolve(self, value: str | Path) -> Path:
        p = Path(value)
        return p if p.is_absolute() else (ROOT / p).resolve()

    def api_key(self, required: bool = True) -> str | None:
        key = os.environ.get(self.model.api_key_env, "").strip()
        if not key:
            if required:
                raise ConfigError(
                    f"缺少模型密钥：请设置环境变量 {self.model.api_key_env}，"
                    "密钥不入配置文件。"
                )
            return None
        return key

    def cost_usd(self, prompt_tokens: int, completion_tokens: int) -> float:
        return (
            prompt_tokens * self.model.prompt_usd_per_1m
            + completion_tokens * self.model.completion_usd_per_1m
        ) / 1_000_000

    def to_dict(self) -> dict[str, Any]:
        """可安全落盘的配置快照，只报告密钥是否存在，不含密钥本身。"""
        data = self.model_dump()
        data.pop("source", None)
        data["model"]["api_key_present"] = self.api_key(required=False) is not None
        return data

    def summary(self) -> dict[str, Any]:
        return {
            "config": self.source,
            "model": self.model.name,
            "base_url": self.model.base_url,
            "api_key_env": self.model.api_key_env,
            "api_key_present": self.api_key(required=False) is not None,
            "max_steps": self.agent.max_steps,
            "token_budget": self.agent.token_budget,
            "cost_budget_usd": self.agent.cost_budget_usd,
            "wall_clock_s": self.agent.wall_clock_s,
            "strategy": self.runner.strategy,
            "max_rounds": self.runner.max_rounds,
            "repeat": self.runner.repeat,
            "paths": {
                "root": str(ROOT),
                "benchmark": str(self.resolve(self.runner.benchmark_dir)),
                "logs": str(self.resolve(self.runner.logs_dir)),
                "workdir": str(self.resolve(self.runner.workdir_root)),
            },
        }

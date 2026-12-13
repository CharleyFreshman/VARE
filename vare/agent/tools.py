"""四个基础工具：search_files / read_file / edit_file / run_tests。

所有访问都被限制在 Workspace 根目录内，参数经 Pydantic 校验，输出按长度截断。
"""

from __future__ import annotations

import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, Field, ValidationError

from vare.config import Config
from vare.execution import CONTAINER_ROOT, docker_command, ensure_docker

SKIP_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".vare_workspaces",
    ".mypy_cache",
    ".venv",
    "node_modules",
}
TEXT_SUFFIXES = {
    ".py", ".md", ".txt", ".toml", ".yaml", ".yml", ".json", ".cfg", ".ini",
    ".js", ".ts", ".tsx", ".html", ".css", ".sql", ".sh", ".ps1", ".csv",
}
MAX_LINE_PREVIEW = 200


class ToolError(RuntimeError):
    """工具执行失败，作为观察结果回给模型，不中断循环。"""


def truncate(text: str, limit: int, keep: str = "head") -> str:
    if len(text) <= limit:
        return text
    dropped = len(text) - limit
    if keep == "tail":
        return f"...[truncated {dropped} chars]...\n" + text[-limit:]
    return text[:limit] + f"\n...[truncated {dropped} chars]"


class Workspace:
    """工具的访问边界与执行参数。"""

    def __init__(
        self,
        root: Path,
        allow_write: bool = True,
        denied_globs: list[str] | None = None,
        max_file_chars: int = 200_000,
        max_output_chars: int = 8000,
        max_search_results: int = 50,
        shell_timeout_s: float = 120.0,
        python: str = "",
        pytest_args: list[str] | None = None,
        test_timeout_s: float = 300.0,
        runner_cfg: Any = None,
    ) -> None:
        self.root = Path(root).resolve()
        self.allow_write = allow_write
        self.denied_globs = list(denied_globs or [])
        self.max_file_chars = max_file_chars
        self.max_output_chars = max_output_chars
        self.max_search_results = max_search_results
        self.shell_timeout_s = shell_timeout_s
        self.python = python or sys.executable
        self.pytest_args = list(pytest_args or ["-q"])
        self.test_timeout_s = test_timeout_s
        self.runner_cfg = runner_cfg
        self.backend = getattr(runner_cfg, "sandbox_backend", "local")

    @classmethod
    def from_config(cls, cfg: Config, root: Path | None = None) -> "Workspace":
        return cls(
            root=root or cfg.resolve(cfg.tools.root),
            allow_write=cfg.tools.allow_write,
            denied_globs=cfg.tools.denied_globs,
            max_file_chars=cfg.tools.max_file_chars,
            max_output_chars=cfg.tools.max_output_chars,
            max_search_results=cfg.tools.max_search_results,
            shell_timeout_s=cfg.tools.shell_timeout_s,
            python=cfg.runner.python,
            pytest_args=cfg.runner.pytest_args,
            test_timeout_s=cfg.runner.test_timeout_s,
            runner_cfg=cfg.runner,
        )

    def rel(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()

    def is_denied(self, rel_path: str) -> bool:
        rel_path = rel_path.replace("\\", "/")
        for pattern in self.denied_globs:
            if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(
                rel_path, pattern.removeprefix("**/")
            ):
                return True
        return False

    def resolve(self, value: str) -> Path:
        candidate = Path(value)
        path = (self.root / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
        if path != self.root and not path.is_relative_to(self.root):
            raise ToolError(f"路径越界: {value} 不在工作区 {self.root} 内")
        if self.is_denied(path.relative_to(self.root).as_posix()):
            raise ToolError(f"路径被禁止访问: {value}")
        return path

    def iter_files(self, base: Path) -> list[Path]:
        if base.is_file():
            return [base]
        files = []
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel_parts = path.relative_to(self.root).parts
            if any(part in SKIP_DIRS for part in rel_parts):
                continue
            if self.is_denied(path.relative_to(self.root).as_posix()):
                continue
            files.append(path)
        return files


def _file_listing(ws: Workspace, limit: int = 12) -> str:
    """报错时附带工作区文件清单：小模型常凭空猜文件名，直接给真实路径比让它再猜有用。"""
    files = [ws.rel(path) for path in ws.iter_files(ws.root)[:limit]]
    return "，".join(files) if files else "（空）"


class SearchArgs(BaseModel):
    pattern: str = Field(description="Python 正则，逐行匹配文件内容")
    path: str = Field(default=".", description="相对工作区的目录或文件路径")
    max_results: int | None = Field(default=None, ge=1, description="最多返回条数")
    case_sensitive: bool = Field(default=False, description="是否大小写敏感")


class ReadArgs(BaseModel):
    path: str = Field(description="相对工作区的文件路径")
    start_line: int = Field(default=1, ge=1, description="起始行号，从 1 开始")
    max_lines: int = Field(default=200, ge=1, le=2000, description="最多读取行数")


class EditArgs(BaseModel):
    path: str = Field(description="相对工作区的文件路径")
    old_string: str = Field(description="必须精确匹配的原文；留空表示新建文件")
    new_string: str = Field(description="替换后的内容")
    count: int = Field(default=1, ge=1, description="期望的精确匹配次数")


class TestArgs(BaseModel):
    target: str = Field(default="", description="pytest 目标，留空表示整个工作区")
    timeout_s: float | None = Field(default=None, gt=0, description="覆盖默认超时秒数")


def search_files(ws: Workspace, args: SearchArgs) -> str:
    try:
        regex = re.compile(args.pattern, 0 if args.case_sensitive else re.IGNORECASE)
    except re.error as exc:
        raise ToolError(f"正则非法: {exc}") from exc
    base = ws.resolve(args.path)
    if not base.exists():
        raise ToolError(f"路径不存在: {args.path}；工作区文件: {_file_listing(ws)}")
    limit = args.max_results or ws.max_search_results
    hits: list[str] = []
    for file in ws.iter_files(base):
        if file.suffix.lower() not in TEXT_SUFFIXES and file.suffix:
            continue
        try:
            text = file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            if regex.search(line):
                hits.append(f"{ws.rel(file)}:{lineno}: {line.strip()[:MAX_LINE_PREVIEW]}")
                if len(hits) >= limit:
                    return truncate(
                        "\n".join(hits) + f"\n[已达上限 {limit} 条]", ws.max_output_chars
                    )
    if not hits:
        return f"未找到匹配 /{args.pattern}/ 于 {args.path}"
    return truncate("\n".join(hits), ws.max_output_chars)


def read_file(ws: Workspace, args: ReadArgs) -> str:
    path = ws.resolve(args.path)
    if not path.exists():
        raise ToolError(f"文件不存在: {args.path}；工作区文件: {_file_listing(ws)}")
    if not path.is_file():
        raise ToolError(f"不是文件: {args.path}")
    size = path.stat().st_size
    if size > ws.max_file_chars:
        raise ToolError(
            f"文件过大 {size} 字节 > {ws.max_file_chars}，请用 start_line/max_lines 分段读取"
        )
    raw = path.read_bytes()
    if b"\x00" in raw[:8192]:
        raise ToolError(f"疑似二进制文件: {args.path}")
    lines = raw.decode("utf-8", errors="replace").splitlines()
    start = args.start_line - 1
    chunk = lines[start : start + args.max_lines]
    if not chunk:
        raise ToolError(f"起始行 {args.start_line} 超出文件行数 {len(lines)}")
    width = len(str(start + len(chunk)))
    body = "\n".join(f"{start + i + 1:>{width}}| {line}" for i, line in enumerate(chunk))
    tail = ""
    if start + len(chunk) < len(lines):
        tail = f"\n...[共 {len(lines)} 行，已显示到 {start + len(chunk)} 行]"
    return truncate(body + tail, ws.max_output_chars)


def edit_file(ws: Workspace, args: EditArgs) -> str:
    if not ws.allow_write:
        raise ToolError("当前工作区为只读，禁止写入")
    path = ws.resolve(args.path)
    if args.old_string == "":
        if path.exists():
            raise ToolError(f"文件已存在，old_string 为空时只能新建: {args.path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args.new_string, encoding="utf-8")
        return f"已新建 {args.path}（{len(args.new_string)} 字符）"
    if not path.is_file():
        raise ToolError(f"文件不存在: {args.path}；工作区文件: {_file_listing(ws)}")
    if path.stat().st_size > ws.max_file_chars:
        raise ToolError(f"文件过大 {path.stat().st_size} 字节，禁止整体编辑")
    text = path.read_text(encoding="utf-8")
    found = text.count(args.old_string)
    if found == 0:
        raise ToolError("old_string 未在文件中找到，请先 read_file 确认原文")
    if found != args.count:
        raise ToolError(f"old_string 匹配 {found} 次，与期望 {args.count} 次不符，请提供更长上下文")
    updated = text.replace(args.old_string, args.new_string, args.count)
    path.write_text(updated, encoding="utf-8")
    changed = updated.count(args.new_string) if args.new_string else 0
    return f"已修改 {args.path}：替换 {args.count} 处，新内容出现 {changed} 次"


def run_tests(ws: Workspace, args: TestArgs) -> str:
    timeout = args.timeout_s or ws.test_timeout_s
    target = args.target or "."
    if ws.backend == "docker":
        ensure_docker()
        argv = ["python", "-m", "pytest", *ws.pytest_args, f"--rootdir={CONTAINER_ROOT}", target]
        cmd = docker_command(
            ws.runner_cfg,
            argv,
            {CONTAINER_ROOT: ws.root},
            CONTAINER_ROOT,
            {"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"},
        )
        cwd = None
    else:
        cmd = [ws.python, "-m", "pytest", *ws.pytest_args, f"--rootdir={ws.root}", target]
        cwd = str(ws.root)
    env = {k: v for k, v in os.environ.items() if k != "PYTEST_ADDOPTS"}
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
        )
    except FileNotFoundError as exc:
        raise ToolError(f"找不到可执行文件（后端 {ws.backend}）: {cmd[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        partial = (exc.stdout or "") + (exc.stderr or "")
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", errors="replace")
        raise ToolError(f"测试超时（{timeout}s）\n{truncate(partial, ws.max_output_chars, 'tail')}") from exc
    output = f"{proc.stdout}{proc.stderr}".strip()
    return f"exit_code={proc.returncode}\n{truncate(output, ws.max_output_chars, 'tail')}"


TOOLS: dict[str, tuple[type[BaseModel], str, Callable[[Workspace, Any], str]]] = {
    "search_files": (
        SearchArgs,
        "按正则搜索工作区内的文本文件，返回 path:line: 内容。用于定位实现与测试。",
        search_files,
    ),
    "read_file": (
        ReadArgs,
        "读取文件指定行范围，返回带行号的内容。改代码前必须先读。",
        read_file,
    ),
    "edit_file": (
        EditArgs,
        "精确替换文件内容。old_string 必须唯一匹配；old_string 留空表示新建文件。",
        edit_file,
    ),
    "run_tests": (
        TestArgs,
        "在工作区运行 pytest 并返回退出码与输出尾部。用于验证修改是否正确。",
        run_tests,
    ),
}


def tool_definitions() -> list[dict[str, Any]]:
    """OpenAI function-calling 格式的工具描述。"""
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": model.model_json_schema(),
            },
        }
        for name, (model, description, _) in TOOLS.items()
    ]


def run_tool(ws: Workspace, name: str, arguments: dict[str, Any]) -> str:
    """执行工具，任何失败都转成 ERROR 文本，保证循环不中断。"""
    entry = TOOLS.get(name)
    if entry is None:
        return f"ERROR: 未知工具 {name}，可用: {', '.join(TOOLS)}"
    model, _, func = entry
    try:
        parsed = model(**arguments)
    except ValidationError as exc:
        return f"ERROR: 参数非法: {exc.errors(include_url=False)}"
    try:
        return func(ws, parsed)
    except ToolError as exc:
        return f"ERROR: {exc}"
    except OSError as exc:
        return f"ERROR: 文件操作失败: {exc}"

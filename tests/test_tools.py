import pytest

from vare.agent.tools import TOOLS, Workspace, run_tool, tool_definitions


@pytest.fixture
def ws(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "calc.py").write_text(
        "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a - b\n",
        encoding="utf-8",
    )
    (tmp_path / "pkg" / "test_calc.py").write_text(
        "from pkg.calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n",
        encoding="utf-8",
    )
    return Workspace(root=tmp_path, pytest_args=["-q", "-p", "no:cacheprovider"])


def test_tool_definitions_shape():
    defs = {d["function"]["name"]: d for d in tool_definitions()}
    assert set(defs) == {"search_files", "read_file", "edit_file", "run_tests"}
    assert defs["read_file"]["function"]["parameters"]["required"] == ["path"]
    assert defs["search_files"]["type"] == "function"


def test_missing_file_error_lists_workspace_files(ws):
    """猜错文件名时要直接给出真实文件，减少「文件不存在」的无效循环。"""
    out = run_tool(ws, "read_file", {"path": "cache.py"})
    assert "文件不存在" in out and "pkg/calc.py" in out
    out = run_tool(ws, "edit_file", {"path": "cache.py", "old_string": "x", "new_string": "y"})
    assert "pkg/test_calc.py" in out


def test_search_finds_and_formats(ws):
    out = run_tool(ws, "search_files", {"pattern": r"def (add|test_add)"})
    assert "pkg/calc.py:1:" in out
    assert "pkg/test_calc.py:4:" in out


def test_search_case_sensitivity(ws):
    assert "未找到" not in run_tool(ws, "search_files", {"pattern": "DEF SUB"})
    assert "未找到" in run_tool(
        ws, "search_files", {"pattern": "DEF SUB", "case_sensitive": True}
    )


def test_search_respects_max_results(ws):
    out = run_tool(ws, "search_files", {"pattern": "def ", "max_results": 1})
    assert "已达上限 1 条" in out


def test_search_bad_regex(ws):
    out = run_tool(ws, "search_files", {"pattern": "(["})
    assert out.startswith("ERROR: 正则非法")


def test_denied_glob_blocks_read_and_search(ws):
    hidden = ws.root / "hidden_tests"
    hidden.mkdir()
    (hidden / "test_secret.py").write_text("SECRET = 42\n", encoding="utf-8")
    ws.denied_globs = ["**/hidden_tests/**"]
    assert "未找到" in run_tool(ws, "search_files", {"pattern": "SECRET"})
    assert "禁止访问" in run_tool(ws, "read_file", {"path": "hidden_tests/test_secret.py"})


def test_path_escape_blocked(ws, tmp_path):
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    out = run_tool(ws, "read_file", {"path": "../outside.txt"})
    assert out.startswith("ERROR: 路径越界")


def test_read_file_line_numbers_and_window(ws):
    out = run_tool(ws, "read_file", {"path": "pkg/calc.py", "start_line": 4, "max_lines": 2})
    assert "4|" in out and "5|" in out
    assert "共 6 行" in out


def test_read_file_binary(ws):
    (ws.root / "blob.bin").write_bytes(b"\x00\x01\x02")
    assert "二进制" in run_tool(ws, "read_file", {"path": "blob.bin"})


def test_edit_file_replaces_exact_match(ws):
    out = run_tool(
        ws,
        "edit_file",
        {"path": "pkg/calc.py", "old_string": "return a + b", "new_string": "return b + a"},
    )
    assert "替换 1 处" in out
    assert "return b + a" in (ws.root / "pkg" / "calc.py").read_text(encoding="utf-8")


def test_edit_file_missing_match(ws):
    out = run_tool(
        ws, "edit_file", {"path": "pkg/calc.py", "old_string": "nope", "new_string": "x"}
    )
    assert "未在文件中找到" in out


def test_edit_file_ambiguous_match(ws):
    out = run_tool(
        ws, "edit_file", {"path": "pkg/calc.py", "old_string": "return a", "new_string": "return a"}
    )
    assert "匹配 2 次" in out


def test_edit_file_creates_new_file(ws):
    out = run_tool(
        ws, "edit_file", {"path": "pkg/new_mod.py", "old_string": "", "new_string": "X = 1\n"}
    )
    assert "已新建" in out
    assert (ws.root / "pkg" / "new_mod.py").read_text(encoding="utf-8") == "X = 1\n"


def test_edit_file_refuses_overwrite(ws):
    out = run_tool(
        ws, "edit_file", {"path": "pkg/calc.py", "old_string": "", "new_string": "X"}
    )
    assert "只能新建" in out


def test_edit_file_readonly_workspace(ws):
    ws.allow_write = False
    out = run_tool(
        ws, "edit_file", {"path": "pkg/calc.py", "old_string": "return a + b", "new_string": "pass"}
    )
    assert "只读" in out


def test_run_tests_success(ws):
    out = run_tool(ws, "run_tests", {})
    assert out.startswith("exit_code=0")


def test_run_tests_failure(ws):
    (ws.root / "pkg" / "test_calc.py").write_text(
        "from pkg.calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 99\n",
        encoding="utf-8",
    )
    out = run_tool(ws, "run_tests", {})
    assert out.startswith("exit_code=1")
    assert "assert" in out


def test_run_tests_does_not_escape_workspace(tmp_path):
    root = tmp_path / "bare"
    root.mkdir()
    (root / "mod.py").write_text("X = 1\n", encoding="utf-8")
    out = run_tool(Workspace(root=root), "run_tests", {})
    assert out.startswith("exit_code=5")


def test_unknown_tool(ws):
    assert run_tool(ws, "rm_rf", {}).startswith("ERROR: 未知工具")


def test_invalid_arguments(ws):
    out = run_tool(ws, "read_file", {"start_line": 0})
    assert out.startswith("ERROR: 参数非法")


def test_all_tools_registered_with_descriptions():
    for name, (model, description, func) in TOOLS.items():
        assert description and callable(func)
        assert model.model_json_schema()["type"] == "object"

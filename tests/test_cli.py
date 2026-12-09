import json

import yaml

from vare.cli import EXIT_ERROR, EXIT_OK, main


def test_doctor_ok(capsys):
    assert main(["doctor"]) == EXIT_OK
    out = capsys.readouterr().out
    assert "max steps" in out
    assert "configs" in out


def test_doctor_json(capsys):
    assert main(["doctor", "--json"]) == EXIT_OK
    payload = capsys.readouterr().out
    assert '"api_key_present"' in payload


def test_doctor_does_not_leak_key(monkeypatch, capsys):
    monkeypatch.setenv("VARE_API_KEY", "sk-leak-me")
    assert main(["doctor", "--json"]) == EXIT_OK
    assert "sk-leak-me" not in capsys.readouterr().out


def _config(tmp_path, extra=None):
    runner = {
        "logs_dir": str(tmp_path / "logs"),
        "workdir_root": str(tmp_path / "ws"),
        "experiments_dir": str(tmp_path / "exp"),
    }
    if extra:
        runner.update(extra)
    path = tmp_path / "cfg.yaml"
    path.write_text(yaml.safe_dump({"runner": runner}), encoding="utf-8")
    return path


FIX_SCRIPT = [
    {
        "tool_calls": [
            {
                "name": "edit_file",
                "arguments": {
                    "path": "calc.py",
                    "old_string": "    return a - b",
                    "new_string": "    return a + b",
                },
            }
        ]
    },
    {"content": "已修复"},
]


def test_run_benchmark_task_with_mock(tmp_path, capsys):
    script = tmp_path / "script.json"
    script.write_text(json.dumps(FIX_SCRIPT), encoding="utf-8")
    code = main(
        ["-c", str(_config(tmp_path)), "run", "--task", "task_001", "--mock", str(script)]
    )
    assert code == EXIT_OK
    out = capsys.readouterr().out
    assert "success       是" in out


def test_run_with_strategy_flag(tmp_path, capsys):
    script = tmp_path / "script.json"
    script.write_text(json.dumps(FIX_SCRIPT), encoding="utf-8")
    code = main(
        [
            "-c",
            str(_config(tmp_path)),
            "run",
            "--task",
            "task_001",
            "--mock",
            str(script),
            "--strategy",
            "recovery",
            "--rounds",
            "2",
        ]
    )
    assert code == EXIT_OK
    assert "strategy      recovery（1 轮" in capsys.readouterr().out


def test_run_unknown_task(tmp_path, capsys):
    code = main(["-c", str(_config(tmp_path)), "run", "--task", "task_999"])
    assert code == EXIT_ERROR
    assert "任务不存在" in capsys.readouterr().err


def test_evaluate_rejects_unknown_task(tmp_path, capsys):
    code = main(["-c", str(_config(tmp_path)), "evaluate", "--tasks", "task_999"])
    assert code == EXIT_ERROR
    assert "未知任务" in capsys.readouterr().err


def test_run_requires_goal(capsys):
    assert main(["run"]) == EXIT_ERROR
    assert "缺少 --task 或 --goal" in capsys.readouterr().err


def test_missing_config_returns_error(tmp_path, capsys):
    assert main(["-c", str(tmp_path / "none.yaml"), "doctor"]) == EXIT_ERROR
    assert "不存在" in capsys.readouterr().err


def test_run_with_mock_script_end_to_end(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    (repo / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n", encoding="utf-8"
    )
    script = [
        {"content": "定位", "tool_calls": [{"name": "search_files", "arguments": {"pattern": "def add"}}]},
        {"tool_calls": [{"name": "read_file", "arguments": {"path": "calc.py"}}]},
        {
            "tool_calls": [
                {
                    "name": "edit_file",
                    "arguments": {
                        "path": "calc.py",
                        "old_string": "    return a - b",
                        "new_string": "    return a + b",
                    },
                }
            ]
        },
        {"tool_calls": [{"name": "run_tests", "arguments": {}}]},
        {"content": "add 已修复"},
    ]
    script_path = tmp_path / "script.json"
    script_path.write_text(json.dumps(script), encoding="utf-8")
    cfg_path = tmp_path / "cfg.yaml"
    cfg_path.write_text(
        yaml.safe_dump({"runner": {"logs_dir": str(tmp_path / "logs")}}), encoding="utf-8"
    )

    code = main(
        [
            "-c",
            str(cfg_path),
            "run",
            "--goal",
            "修复 add",
            "--path",
            str(repo),
            "--mock",
            str(script_path),
        ]
    )
    assert code == EXIT_OK
    assert "return a + b" in (repo / "calc.py").read_text(encoding="utf-8")
    runs = list((tmp_path / "logs").iterdir())
    assert len(runs) == 1
    assert (runs[0] / "result.json").exists()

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


def test_run_not_implemented_yet(capsys):
    assert main(["run", "--task", "task_001"]) == EXIT_ERROR
    assert "尚未实现" in capsys.readouterr().err


def test_missing_config_returns_error(tmp_path, capsys):
    assert main(["-c", str(tmp_path / "none.yaml"), "doctor"]) == EXIT_ERROR
    assert "不存在" in capsys.readouterr().err

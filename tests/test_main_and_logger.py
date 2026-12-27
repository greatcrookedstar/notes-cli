import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import main as cli_main
from notescli.logger import setup_logging


def test_setup_logging_creates_file_and_handlers(tmp_path):
    log_file = tmp_path / "app.log"
    logger = setup_logging(log_file, verbose=True)
    logger.info("test info")
    logger.debug("test debug")
    assert log_file.exists()
    text = log_file.read_text(encoding="utf-8")
    assert "test info" in text and "test debug" in text
    assert len(logger.handlers) >= 2


def test_setup_logging_not_verbose(tmp_path):
    log_file = tmp_path / "app2.log"
    logger = setup_logging(log_file, verbose=False)
    logger.info("only info")
    assert "only info" in log_file.read_text(encoding="utf-8")


def test_load_data_valid_file(tmp_path, sample_notes):
    p = tmp_path / "notes.json"
    p.write_text(json.dumps(sample_notes, ensure_ascii=False), encoding="utf-8")
    loaded = cli_main.load_data(str(p))
    assert len(loaded) == len(sample_notes)


def test_load_data_permission_error(tmp_path, monkeypatch):
    p = tmp_path / "notes.json"
    p.write_text("[]", encoding="utf-8")

    def boom(self, *args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "read_text", boom)
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(p))
    assert exc.value.code == 1


def test_save_data_permission_error(tmp_path, monkeypatch):
    def boom(self, *args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "write_text", boom)
    with pytest.raises(SystemExit) as exc:
        cli_main.save_data(str(tmp_path / "out.json"), [])
    assert exc.value.code == 2


def test_save_data_os_error(tmp_path, monkeypatch):
    def boom(self, *args, **kwargs):
        raise OSError("disk error")

    monkeypatch.setattr(Path, "write_text", boom)
    with pytest.raises(SystemExit) as exc:
        cli_main.save_data(str(tmp_path / "out.json"), [])
    assert exc.value.code == 2


def test_mode_process_no_filters(sample_notes):
    args = SimpleNamespace(tag=None, after_date=None, keyword=None, sort_date=False)
    assert cli_main.mode_process(sample_notes, args) == sample_notes


def test_mode_process_with_filters_and_sort(sample_notes):
    args = SimpleNamespace(tag="работа", after_date=None, keyword=None, sort_date=True)
    res = cli_main.mode_process(sample_notes, args)
    assert len(res) == 2
    assert res[0]["created_at"] <= res[1]["created_at"]


def test_mode_analyze_prints(sample_notes, capsys):
    args = SimpleNamespace(tag="работа", after_date=None, keyword=None, sort_date=False)
    res = cli_main.mode_analyze(sample_notes, args)
    out = capsys.readouterr().out
    assert "Количество" in out
    assert "История" in out
    assert "Дубликаты" in out
    assert len(res) == 2


def test_mode_stats_prints(sample_notes, capsys):
    cli_main.mode_stats(sample_notes, SimpleNamespace())
    out = capsys.readouterr().out
    assert "Статистика по заметкам" in out
    assert "Всего заметок" in out


def test_main_success_process(tmp_path, sample_notes, monkeypatch):
    inp = tmp_path / "notes.json"
    inp.write_text(json.dumps(sample_notes, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "output.json"
    monkeypatch.setattr(
        sys, "argv",
        ["main.py", "-i", str(inp), "-o", str(out), "-m", "process", "--tag", "работа"],
    )
    assert cli_main.main() == 0
    assert out.exists()
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert len(saved) == 2


def test_main_success_analyze(tmp_path, sample_notes, monkeypatch):
    inp = tmp_path / "notes.json"
    inp.write_text(json.dumps(sample_notes, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "out_a.json"
    monkeypatch.setattr(
        sys, "argv",
        ["main.py", "-i", str(inp), "-o", str(out), "-m", "analyze", "--keyword", "проект"],
    )
    assert cli_main.main() == 0
    assert out.exists()


def test_main_success_stats(tmp_path, sample_notes, monkeypatch, capsys):
    inp = tmp_path / "notes.json"
    inp.write_text(json.dumps(sample_notes, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(
        sys, "argv",
        ["main.py", "-i", str(inp), "-m", "stats"],
    )
    assert cli_main.main() == 0
    assert "Статистика по заметкам" in capsys.readouterr().out


def test_main_value_error_returns_3(tmp_path, monkeypatch):
    inp = tmp_path / "notes.json"
    inp.write_text(json.dumps([{"bad": 1}]), encoding="utf-8")
    # спровоцируем ValueError при передаче невалидных параметров/фильтров
    monkeypatch.setattr(
        sys, "argv",
        ["main.py", "-i", str(inp), "-m", "process", "--tag", "x"],
    )
    # подменим build_filters, чтобы выбросил ValueError
    monkeypatch.setattr(cli_main, "build_filters", lambda args: (_ for _ in ()).throw(ValueError("bad params")))
    assert cli_main.main() == 3


def test_main_unexpected_exception_returns_1(monkeypatch):
    monkeypatch.setattr(cli_main, "load_data", lambda p: (_ for _ in ()).throw(RuntimeError("boom")))
    monkeypatch.setattr(sys, "argv", ["main.py", "-i", "x.json", "-m", "process"])
    assert cli_main.main() == 1
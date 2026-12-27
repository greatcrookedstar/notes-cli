import json
import sys
import pytest
import main as cli_main
from notescli.analyzers import NoteBook
from notescli.factories import create_tag_filter


def test_empty_notes(empty_notes):
    assert create_tag_filter("работа")(empty_notes) == []


def test_single_note(single_note):
    book = NoteBook(single_note)
    assert len(book) == 1


def test_load_data_missing_file(tmp_path):
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(tmp_path / "nope.json"))
    assert exc.value.code == 1


def test_load_data_dir(tmp_path):
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(tmp_path))
    assert exc.value.code == 1


def test_load_data_broken_json(tmp_path):
    p = tmp_path / "broken.json"
    p.write_text("{ broken", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(p))
    assert exc.value.code == 3


def test_load_data_empty(tmp_path):
    p = tmp_path / "empty.json"
    p.write_text("", encoding="utf-8")
    assert cli_main.load_data(str(p)) == []


def test_save_data(tmp_path, sample_notes):
    out = tmp_path / "out.json"
    cli_main.save_data(str(out), sample_notes)
    assert json.loads(out.read_text(encoding="utf-8")) == sample_notes


def test_parse_args_invalid_mode(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "-i", "x.json", "-m", "WRONG"])
    with pytest.raises(SystemExit) as exc:
        cli_main.parse_args()
    assert exc.value.code == 2
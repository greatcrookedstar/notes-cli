import json
import sys
from types import SimpleNamespace
import pytest
import main as cli_main
from statscli.analyzers import compute_statistics
from statscli.factories import create_normalizer, create_outlier_filter, create_range_filter
from statscli.pipeline import StatsPipeline


def test_empty_input_filters_and_pipeline(empty_values):
    assert create_range_filter(10, 20)(empty_values) == []
    assert create_outlier_filter(10)(empty_values) == []
    assert create_normalizer("minmax")(empty_values) == []
    assert StatsPipeline([create_range_filter(10, 20)]).process(empty_values) == []


def test_all_values_pass_range_filter(clean_values):
    assert create_range_filter(0, 1000)(clean_values) == clean_values


def test_no_values_pass_range_filter(clean_values):
    assert create_range_filter(100, 200)(clean_values) == []


def test_single_value_filters_and_stats(single_value):
    assert create_range_filter(40, 50)(single_value) == [42.0]
    st = compute_statistics(single_value)
    assert st["median"] == 42.0 and st["variance"] == 0.0


def test_load_data_missing_file_exits_1(tmp_path):
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(tmp_path / "nope.txt"))
    assert exc.value.code == 1


def test_load_data_directory_exits_1(tmp_path):
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(tmp_path))
    assert exc.value.code == 1


def test_load_data_invalid_format_exits_3(tmp_path):
    p = tmp_path / "bad.txt"
    p.write_text("abc def", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        cli_main.load_data(str(p))
    assert exc.value.code == 3


def test_load_data_empty_file_returns_empty(tmp_path):
    p = tmp_path / "empty.txt"
    p.write_text("", encoding="utf-8")
    assert cli_main.load_data(str(p)) == []


def test_save_data_writes_txt(tmp_path):
    out = tmp_path / "out.txt"
    cli_main.save_data(str(out), [1.5, 2.5])
    assert out.read_text(encoding="utf-8").splitlines() == ["1.5", "2.5"]


def test_save_data_writes_json(tmp_path):
    out = tmp_path / "out.json"
    cli_main.save_data(str(out), [1.5, 2.5])
    assert json.loads(out.read_text(encoding="utf-8")) == [1.5, 2.5]


def test_parse_args_invalid_mode_exits(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "-i", "x.txt", "-m", "unknown"])
    with pytest.raises(SystemExit) as exc:
        cli_main.parse_args()
    assert exc.value.code == 2


def test_mode_process_no_filters_returns_data(sample_values):
    args = SimpleNamespace(min_value=None, max_value=None, outlier_threshold=None, normalize="none")
    assert cli_main.mode_process(sample_values, args) == sample_values


def test_mode_process_applies_filters(sample_values):
    args = SimpleNamespace(min_value=10.0, max_value=20.0, outlier_threshold=None, normalize="minmax")
    res = cli_main.mode_process(sample_values, args)
    assert len(res) == 7
    assert all(0.0 <= x <= 1.0 for x in res)


def test_mode_stats_prints_metrics(sample_values, capsys):
    cli_main.mode_stats(sample_values, SimpleNamespace())
    out = capsys.readouterr().out
    assert "Количество" in out and "Среднее" in out


def test_main_success_returns_0(tmp_path, monkeypatch):
    inp = tmp_path / "values.txt"
    inp.write_text("12.5\n15.3\n100.0\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    monkeypatch.setattr(
        sys, "argv",
        ["main.py", "-i", str(inp), "-o", str(out), "-m", "process", "--min-value", "10", "--max-value", "20"],
    )
    assert cli_main.main() == 0
    assert out.exists()
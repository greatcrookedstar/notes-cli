import pytest
from statscli.analyzers import Dataset, compute_statistics
from statscli.factories import create_range_filter


def test_dataset_from_string_parses_numbers():
    ds = Dataset.from_string("1.0, 2.5\n3")
    assert ds.data == [1.0, 2.5, 3.0]


def test_dataset_from_string_invalid_raises():
    with pytest.raises(ValueError):
        Dataset.from_string("1.0 abc 3")


def test_dataset_len_getitem_iter(sample_values):
    ds = Dataset(sample_values)
    assert len(ds) == 8
    assert ds[0] == 12.5
    assert list(ds) == sample_values


def test_dataset_call_updates_data_and_history(sample_values):
    ds = Dataset(sample_values)
    ds(create_range_filter(10, 20))
    assert len(ds) == 7
    assert "range_filter" in ds.history()[0]


def test_dataset_str_is_readable(sample_values):
    ds = Dataset(sample_values, name="Test")
    text = str(ds)
    assert "Test" in text
    assert "object at" not in text


def test_dataset_history_returns_copy(sample_values):
    ds = Dataset(sample_values)
    ds(create_range_filter(10, 20))
    h = ds.history()
    h.append("FAKE")
    assert "FAKE" not in ds.history()


def test_dataset_from_file_txt(tmp_path):
    p = tmp_path / "values.txt"
    p.write_text("1.5\n2.5\n3.5\n", encoding="utf-8")
    assert Dataset.from_file(p).data == [1.5, 2.5, 3.5]


def test_dataset_from_file_json(tmp_path):
    p = tmp_path / "values.json"
    p.write_text("[1.5, 2.5, 3.5]", encoding="utf-8")
    assert Dataset.from_file(p).data == [1.5, 2.5, 3.5]


def test_dataset_from_file_empty(tmp_path):
    p = tmp_path / "empty.txt"
    p.write_text("", encoding="utf-8")
    assert len(Dataset.from_file(p)) == 0


def test_compute_statistics_basic():
    st = compute_statistics([1.0, 2.0, 3.0, 4.0])
    assert st["count"] == 4
    assert st["mean"] == 2.5
    assert st["median"] == 2.5
    assert abs(st["variance"] - 1.25) < 1e-9


def test_compute_statistics_empty():
    st = compute_statistics([])
    assert st["count"] == 0
    assert st["mean"] is None


def test_compute_statistics_single():
    st = compute_statistics([7.0])
    assert st["median"] == 7.0
    assert st["variance"] == 0.0
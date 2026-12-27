from notescli.factories import create_date_filter, create_tag_filter
from notescli.pipeline import NotesPipeline


def test_pipeline_process(sample_notes):
    pipe = NotesPipeline([create_tag_filter("работа"), create_date_filter("2026-11-01")])
    res = pipe.process(sample_notes)
    assert len(res) == 1


def test_pipeline_len_and_iter():
    ops = [create_tag_filter("работа"), create_date_filter("2026-11-01")]
    pipe = NotesPipeline(ops)
    assert len(pipe) == 2
    assert list(pipe) == ops


def test_pipeline_empty_returns_copy(sample_notes):
    res = NotesPipeline([]).process(sample_notes)
    assert res == sample_notes and res is not sample_notes
import pytest
from notescli.factories import (
    create_date_filter,
    create_keyword_search,
    create_pipeline,
    create_tag_filter,
)


def test_tag_filter_leaves_matching(sample_notes):
    res = create_tag_filter("работа")(sample_notes)
    assert len(res) == 2


def test_tag_filter_case_insensitive(sample_notes):
    res = create_tag_filter("РАБОТА")(sample_notes)
    assert len(res) == 2


def test_tag_filter_empty(empty_notes):
    assert create_tag_filter("работа")(empty_notes) == []


def test_date_filter_leaves_after(sample_notes):
    res = create_date_filter("2026-11-01")(sample_notes)
    assert len(res) == 3


def test_date_filter_empty(empty_notes):
    assert create_date_filter("2026-01-01")(empty_notes) == []


def test_keyword_search_title_and_content(sample_notes):
    res = create_keyword_search("проект")(sample_notes)
    assert len(res) == 2


def test_keyword_search_none(sample_notes):
    assert create_keyword_search("космос")(sample_notes) == []


@pytest.mark.parametrize(
    "tag, expected",
    [
        ("работа", 2),
        ("учёба", 1),
        ("дом", 1),
        ("нет_тега", 0),
    ],
)
def test_tag_filter_parametrized(sample_notes, tag, expected):
    assert len(create_tag_filter(tag)(sample_notes)) == expected


def test_pipeline_applies_in_order(sample_notes):
    pipe = create_pipeline([
        create_tag_filter("работа"),
        create_date_filter("2026-11-01"),
    ])
    res = pipe(sample_notes)
    assert len(res) == 1
    assert res[0]["created_at"] == "2026-11-25"


def test_pipeline_empty_returns_copy(sample_notes):
    res = create_pipeline([])(sample_notes)
    assert res == sample_notes and res is not sample_notes
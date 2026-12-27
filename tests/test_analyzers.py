import pytest
from notescli.analyzers import NoteBook, sort_notes_by_date
from notescli.factories import create_tag_filter


def test_notebook_from_json(tmp_path):
    p = tmp_path / "notes.json"
    p.write_text('[{"title": "A", "tags": ["t"], "created_at": "2026-01-01"}]', encoding="utf-8")
    book = NoteBook.from_json(p)
    assert len(book) == 1


def test_notebook_from_notes_list(sample_notes):
    book = NoteBook.from_notes_list(sample_notes)
    assert len(book) == 4


def test_notebook_len_getitem_iter(sample_notes):
    book = NoteBook(sample_notes)
    assert len(book) == 4
    assert book[0]["title"] == "Идеи для проекта"
    assert len(list(book)) == 4


def test_notebook_call_updates_history(sample_notes):
    book = NoteBook(sample_notes)
    book(create_tag_filter("работа"))
    assert len(book) == 2
    assert "tag_filter" in book.history()[0]


def test_notebook_str(sample_notes):
    book = NoteBook(sample_notes, name="Test")
    assert "Test" in str(book)
    assert "object at" not in str(book)


def test_find_duplicates(sample_notes):
    book = NoteBook(sample_notes)
    assert book.find_duplicates() == ["Идеи для проекта"]


def test_group_by_tags(sample_notes):
    book = NoteBook(sample_notes)
    groups = book.group_by_tags()
    assert groups["работа"] == 2


def test_date_stats(sample_notes):
    book = NoteBook(sample_notes)
    st = book.date_stats()
    assert st["min_date"] == "2026-10-15"
    assert st["max_date"] == "2026-11-25"


def test_sort_by_date(sample_notes):
    book = NoteBook(sample_notes)
    sorted_book = book.sort_by_date()
    assert sorted_book[0]["created_at"] == "2026-10-15"
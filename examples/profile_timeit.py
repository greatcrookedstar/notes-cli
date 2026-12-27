import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from notescli.analyzers import NoteBook
from notescli.factories import create_date_filter, create_keyword_search, create_tag_filter
from notescli.pipeline import NotesPipeline

NOTES = [
    {"title": "Идеи для проекта", "content": "Сделать CLI", "tags": ["работа", "python"], "created_at": "2026-10-15"},
    {"title": "Список книг", "content": "Чистый код", "tags": ["учёба", "книги"], "created_at": "2026-11-01"},
    {"title": "Рецепт", "content": "Паста карбонара", "tags": ["дом", "кулинария"], "created_at": "2026-11-20"},
]
N = 10_000


def bench(label, func):
    elapsed = timeit.timeit(func, number=N)
    print(f"{label:<30} {elapsed:.4f} сек ({elapsed / N * 1000:.6f} мс/вызов)")


if __name__ == "__main__":
    print(f"timeit: {N} вызовов")
    bench("tag_filter('работа')", lambda: create_tag_filter("работа")(NOTES))
    bench("date_filter('2026-11-01')", lambda: create_date_filter("2026-11-01")(NOTES))
    bench("keyword_search('код')", lambda: create_keyword_search("код")(NOTES))
    pipe = NotesPipeline([create_tag_filter("работа")])
    bench("NotesPipeline.process", lambda: pipe.process(NOTES))
    book = NoteBook(NOTES)
    bench("NoteBook.find_duplicates", lambda: book.find_duplicates())
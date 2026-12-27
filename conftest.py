import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

@pytest.fixture
def sample_notes():
    return [
        {"title": "Идеи для проекта", "content": "Сделать CLI", "tags": ["работа", "python"], "created_at": "2026-10-15"},
        {"title": "Список книг", "content": "Чистый код", "tags": ["учёба", "книги"], "created_at": "2026-11-01"},
        {"title": "Рецепт", "content": "Паста карбонара", "tags": ["дом", "кулинария"], "created_at": "2026-11-20"},
        {"title": "Идеи для проекта", "content": "Дубликат", "tags": ["работа"], "created_at": "2026-11-25"},
    ]

@pytest.fixture
def empty_notes():
    return []

@pytest.fixture
def single_note():
    return [{"title": "Одна заметка", "content": "текст", "tags": ["разное"], "created_at": "2026-12-01"}]
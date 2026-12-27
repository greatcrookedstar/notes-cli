"""Пакет notescli — управление заметками."""
__version__ = "1.0.0"

from .analyzers import NoteBook, sort_notes_by_date
from .logger import setup_logging
from .pipeline import NotesPipeline

__all__ = [
    "setup_logging",
    "NoteBook",
    "NotesPipeline",
    "sort_notes_by_date",
    "__version__",
]
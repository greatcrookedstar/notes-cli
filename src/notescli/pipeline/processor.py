import logging
from typing import Callable, Iterator, List
from ..analyzers.notebook import Note


class NotesPipeline:

    def __init__(self, filters: List[Callable]) -> None:
        self._filters = list(filters)

    def process(self, notes: List[Note]) -> List[Note]:
        logger = logging.getLogger("notescli")
        current = list(notes)
        for f in self._filters:
            name = getattr(f, "custom_name", getattr(f, "__name__", str(f)))
            current = f(current)
            logger.debug(f"[PIPELINE] {name}: осталось {len(current)} заметок")
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[Callable]:
        return iter(self._filters)
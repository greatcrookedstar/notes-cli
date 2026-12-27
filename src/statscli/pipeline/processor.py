import logging
from typing import Callable, Iterator, List


class StatsPipeline:

    def __init__(self, transforms: List[Callable]) -> None:
        self._transforms = list(transforms)

    def process(self, values: List[float]) -> List[float]:
        logger = logging.getLogger("statscli")
        current = list(values)
        for t in self._transforms:
            name = getattr(t, "custom_name", getattr(t, "__name__", str(t)))
            current = t(current)
            logger.debug(f"[PIPELINE] {name}: осталось {len(current)}")
        return current

    def __len__(self) -> int:
        return len(self._transforms)

    def __iter__(self) -> Iterator[Callable]:
        return iter(self._transforms)
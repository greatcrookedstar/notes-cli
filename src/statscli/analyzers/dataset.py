import json
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Union


class Dataset:

    def __init__(self, values: List[float], name: str = "Dataset") -> None:
        self._data: List[float] = list(values)
        self.name = name
        self._history: List[str] = []

    def __len__(self) -> int:
        return len(self._data)

    def __getitem__(self, index: int) -> float:
        return self._data[index]

    def __iter__(self) -> Iterator[float]:
        return iter(self._data)

    def __str__(self) -> str:
        if not self._data:
            return f"{self.name}: []"
        preview = ", ".join(f"{x:.4g}" for x in self._data[:5])
        if len(self._data) > 5:
            preview += f", ... (всего {len(self._data)})"
        return f"{self.name}: [{preview}]"

    def __call__(self, transform: Callable[[List[float]], List[float]]) -> None:
        self._data = transform(self._data)
        name = getattr(transform, "custom_name", getattr(transform, "__name__", str(transform)))
        self._history.append(name)

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def data(self) -> List[float]:
        return list(self._data)

    @classmethod
    def from_string(cls, text: str) -> "Dataset":
        tokens = text.replace(",", " ").replace(";", " ").split()
        values: List[float] = []
        for tok in tokens:
            try:
                values.append(float(tok))
            except ValueError as exc:
                raise ValueError(f"Не число: '{tok}'") from exc
        return cls(values, name="FromString")

    @classmethod
    def from_file(cls, filepath: Union[str, Path]) -> "Dataset":
        path = Path(filepath)
        content = path.read_text(encoding="utf-8")
        stripped = content.strip()
        if not stripped:
            return cls([], name=f"File:{path.name}")
        if stripped.startswith("["):
            parsed = json.loads(stripped)
            if not isinstance(parsed, list):
                raise ValueError("JSON должен быть списком чисел")
            values: List[float] = []
            for item in parsed:
                if isinstance(item, bool) or not isinstance(item, (int, float)):
                    raise ValueError(f"Элемент не число: {item!r}")
                values.append(float(item))
            return cls(values, name=f"File:{path.name}")
        return cls.from_string(content)


def compute_statistics(values: List[float]) -> Dict[str, Any]:
    count = len(values)
    if count == 0:
        return {
            "count": 0, "min": None, "max": None, "mean": None,
            "median": None, "variance": None, "std": None, "range": None,
        }
    mean = sum(values) / count
    ordered = sorted(values)
    mid = count // 2
    median = ordered[mid] if count % 2 else (ordered[mid - 1] + ordered[mid]) / 2
    variance = sum((x - mean) ** 2 for x in values) / count
    std = variance ** 0.5
    return {
        "count": count,
        "min": ordered[0],
        "max": ordered[-1],
        "mean": mean,
        "median": median,
        "variance": variance,
        "std": std,
        "range": ordered[-1] - ordered[0],
    }
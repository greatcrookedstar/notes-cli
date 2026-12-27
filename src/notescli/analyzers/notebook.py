import json
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Tuple, Union

Note = Dict[str, Any]


class NoteBook:

    def __init__(self, notes: List[Note], name: str = "NoteBook") -> None:
        self._notes: List[Note] = [dict(n) for n in notes]
        self.name = name
        self._history: List[str] = []

    def __len__(self) -> int:
        return len(self._notes)

    def __getitem__(self, index: int) -> Note:
        return self._notes[index]

    def __iter__(self) -> Iterator[Note]:
        return iter(self._notes)

    def __str__(self) -> str:
        if not self._notes:
            return f"{self.name}: []"
        preview = ", ".join(str(n.get("title", "?")) for n in self._notes[:3])
        if len(self._notes) > 3:
            preview += f", ... (всего {len(self._notes)})"
        return f"{self.name}: [{preview}]"

    def __call__(self, filter_func: Callable[[List[Note]], List[Note]]) -> None:
        self._notes = filter_func(self._notes)
        op_name = getattr(filter_func, "custom_name", getattr(filter_func, "__name__", str(filter_func)))
        self._history.append(op_name)

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def notes(self) -> List[Note]:
        return [dict(n) for n in self._notes]

    @classmethod
    def from_json(cls, filepath: Union[str, Path]) -> "NoteBook":
        path = Path(filepath)
        content = path.read_text(encoding="utf-8")
        stripped = content.strip()
        if not stripped:
            return cls([], name=f"File:{path.name}")
        data = json.loads(stripped)
        if not isinstance(data, list):
            raise ValueError("JSON должен содержать список заметок")
        notes: List[Note] = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Каждая заметка должна быть объектом (dict)")
            notes.append(item)
        return cls(notes, name=f"File:{path.name}")

    @classmethod
    def from_notes_list(cls, notes: List[Note], name: str = "FromList") -> "NoteBook":
        return cls(notes, name=name)

    def find_duplicates(self) -> List[str]:
        counts: Dict[str, int] = {}
        for n in self._notes:
            title = str(n.get("title", "")).strip()
            if title:
                counts[title] = counts.get(title, 0) + 1
        return [title for title, cnt in counts.items() if cnt > 1]

    def group_by_tags(self) -> Dict[str, int]:
        result: Dict[str, int] = {}
        for n in self._notes:
            for tag in n.get("tags", []):
                tag_str = str(tag)
                result[tag_str] = result.get(tag_str, 0) + 1
        return result

    def date_stats(self) -> Dict[str, Any]:
        dates = [str(n.get("created_at", "")) for n in self._notes if n.get("created_at")]
        if not dates:
            return {"count": 0, "min_date": None, "max_date": None}
        return {
            "count": len(dates),
            "min_date": min(dates),
            "max_date": max(dates),
        }

    def sort_by_date(self) -> "NoteBook":
        ordered = sorted(self._notes, key=lambda n: str(n.get("created_at", "")))
        return self.__class__(ordered, name=f"{self.name}_sorted")


def sort_notes_by_date(notes: List[Note]) -> List[Note]:
    return sorted(notes, key=lambda n: str(n.get("created_at", "")))
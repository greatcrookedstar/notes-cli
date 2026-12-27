from typing import Any, Callable, Dict, List

Note = Dict[str, Any]
NoteFilter = Callable[[List[Note]], List[Note]]


def create_tag_filter(tag: str) -> NoteFilter:
    tag_lower = tag.strip().lower()

    def filt(notes: List[Note]) -> List[Note]:
        return [
            n for n in notes
            if any(str(t).lower() == tag_lower for t in n.get("tags", []))
        ]

    filt.custom_name = f"tag_filter('{tag}')"
    return filt


def create_date_filter(after_date: str) -> NoteFilter:
    def filt(notes: List[Note]) -> List[Note]:
        return [
            n for n in notes
            if str(n.get("created_at", "")) >= after_date
        ]

    filt.custom_name = f"date_filter(>= {after_date})"
    return filt


def create_keyword_search(keyword: str) -> NoteFilter:
    kw = keyword.lower()

    def filt(notes: List[Note]) -> List[Note]:
        return [
            n for n in notes
            if kw in str(n.get("title", "")).lower()
            or kw in str(n.get("content", "")).lower()
        ]

    filt.custom_name = f"keyword_search('{keyword}')"
    return filt


def create_pipeline(filters: List[NoteFilter]) -> NoteFilter:
    def pipe(notes: List[Note]) -> List[Note]:
        res = list(notes)
        for f in filters:
            res = f(res)
        return res

    pipe.custom_name = "pipeline"
    return pipe
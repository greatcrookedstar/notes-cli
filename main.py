import argparse
import json
import logging
import sys
from pathlib import Path
from typing import List

sys.path.append(str(Path(__file__).parent / "src"))

from notescli import NoteBook, NotesPipeline, __version__, setup_logging, sort_notes_by_date
from notescli.factories import (
    create_date_filter,
    create_keyword_search,
    create_tag_filter,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="notes-cli",
        description="Система управления заметками: фильтрация по тегам, датам и ключевым словам.",
    )
    parser.add_argument("-i", "--input", required=True, help="Путь к входному JSON файлу")
    parser.add_argument("-o", "--output", default="data/output.json", help="Путь к выходному JSON")
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="DEBUG-вывод в консоль")
    parser.add_argument("--tag", type=str, default=None, help="Фильтр по тегу")
    parser.add_argument("--after-date", type=str, default=None, help="Дата создания >= YYYY-MM-DD")
    parser.add_argument("--keyword", type=str, default=None, help="Поиск по заголовку/содержимому")
    parser.add_argument("--sort-date", action="store_true", help="Отсортировать по дате создания")
    return parser.parse_args()


def build_filters(args: argparse.Namespace) -> List:
    filters: List = []
    if args.tag is not None:
        filters.append(create_tag_filter(args.tag))
    if args.after_date is not None:
        filters.append(create_date_filter(args.after_date))
    if args.keyword is not None:
        filters.append(create_keyword_search(args.keyword))
    return filters


def load_data(filepath: str) -> List[dict]:
    logger = logging.getLogger("notescli")
    path = Path(filepath)
    if not path.exists():
        logger.error(f"Файл не найден: {path}")
        sys.exit(1)
    if path.is_dir():
        logger.error(f"Указан путь к папке: {path}")
        sys.exit(1)
    try:
        book = NoteBook.from_json(path)
    except PermissionError:
        logger.error(f"Нет прав на чтение: {path}")
        sys.exit(1)
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error(f"Некорректный JSON в {path}: {exc}")
        sys.exit(3)

    if len(book) == 0:
        logger.warning(f"Файл пуст или не содержит заметок: {path}")
    else:
        logger.info(f"Загружен файл: {path} ({len(book)} заметок)")
    return book.notes


def save_data(filepath: str, notes: List[dict]) -> None:
    logger = logging.getLogger("notescli")
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(notes, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info(f"Результат сохранён: {path} ({len(notes)} заметок)")
    except PermissionError:
        logger.error(f"Нет прав на запись: {path}")
        sys.exit(2)
    except OSError as exc:
        logger.error(f"Ошибка записи: {exc}")
        sys.exit(2)


def mode_process(data: List[dict], args: argparse.Namespace) -> List[dict]:
    logger = logging.getLogger("notescli")
    filters = build_filters(args)
    if not filters and not args.sort_date:
        logger.warning("Фильтры не заданы — возвращаю исходные заметки")
        return data
    result = data
    if filters:
        result = NotesPipeline(filters).process(data)
    if args.sort_date:
        result = sort_notes_by_date(result)
    logger.info(f"process: {len(data)} -> {len(result)} заметок")
    return result


def mode_analyze(data: List[dict], args: argparse.Namespace) -> List[dict]:
    logger = logging.getLogger("notescli")
    book = NoteBook(data, name="Analysis")
    for f in build_filters(args):
        book(f)
    logger.info(f"analyze: заметок={len(book)}, история={book.history()}")
    print(f"Книга: {book}")
    print(f"Количество: {len(book)}")
    print(f"История: {book.history()}")
    print(f"Дубликаты: {book.find_duplicates()}")
    print(f"По тегам: {book.group_by_tags()}")
    return book.notes


def mode_stats(data: List[dict], args: argparse.Namespace) -> List[dict]:
    book = NoteBook(data, name="Stats")
    stats = book.date_stats()
    print("Статистика по заметкам:")
    print(f"  Всего заметок: {len(book)}")
    print(f"  Уникальных тегов: {len(book.group_by_tags())}")
    print(f"  Дубликаты по названию: {book.find_duplicates()}")
    print(f"  Даты: count={stats['count']}, min={stats['min_date']}, max={stats['max_date']}")
    return data


def main() -> int:
    args = parse_args()
    logger = setup_logging(Path("data/app.log"), verbose=args.verbose)
    logger.info(f"Запуск notes-cli v{__version__}")
    logger.debug(f"Аргументы: {vars(args)}")

    try:
        data = load_data(args.input)

        if args.mode == "process":
            result = mode_process(data, args)
        elif args.mode == "analyze":
            result = mode_analyze(data, args)
        else:
            result = mode_stats(data, args)

        if args.mode != "stats":
            save_data(args.output, result)

        logger.info("Работа завершена")
        return 0
    except ValueError as exc:
        logger.error(f"Ошибка параметров: {exc}")
        return 3
    except Exception as exc:  # noqa: BLE001
        logger.error(f"Непредвиденная ошибка: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
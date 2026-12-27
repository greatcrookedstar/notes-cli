import argparse
import json
import logging
import sys
from pathlib import Path
from typing import List

sys.path.append(str(Path(__file__).parent / "src"))

from statscli import Dataset, StatsPipeline, __version__, setup_logging
from statscli.analyzers import compute_statistics
from statscli.factories import (
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="stats-cli",
        description="Калькулятор статистики: фильтрация, нормализация и анализ чисел.",
    )
    parser.add_argument("-i", "--input", required=True, help="Входной файл (.txt или .json)")
    parser.add_argument("-o", "--output", default="data/output.txt", help="Выходной файл")
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="DEBUG-вывод в консоль")
    parser.add_argument("--min-value", type=float, default=None, help="Минимум диапазона")
    parser.add_argument("--max-value", type=float, default=None, help="Максимум диапазона")
    parser.add_argument("--outlier-threshold", type=float, default=None, help="Порог выбросов")
    parser.add_argument(
        "--normalize",
        choices=["none", "minmax", "zscore"],
        default="none",
        help="Метод нормализации",
    )
    return parser.parse_args()


def build_transforms(args: argparse.Namespace) -> List:
    transforms: List = []
    if args.min_value is not None or args.max_value is not None:
        transforms.append(create_range_filter(args.min_value, args.max_value))
    if args.outlier_threshold is not None:
        transforms.append(create_outlier_filter(args.outlier_threshold))
    if args.normalize != "none":
        transforms.append(create_normalizer(args.normalize))
    return transforms


def load_data(filepath: str) -> List[float]:
    logger = logging.getLogger("statscli")
    path = Path(filepath)
    if not path.exists():
        logger.error(f"Файл не найден: {path}")
        sys.exit(1)
    if path.is_dir():
        logger.error(f"Это папка, а не файл: {path}")
        sys.exit(1)
    try:
        dataset = Dataset.from_file(path)
    except PermissionError:
        logger.error(f"Нет прав на чтение: {path}")
        sys.exit(1)
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error(f"Некорректный формат в {path}: {exc}")
        sys.exit(3)

    if len(dataset) == 0:
        logger.warning(f"Файл пуст: {path}")
    else:
        logger.info(f"Загружен файл: {path} ({len(dataset)} значений)")
    return dataset.data


def save_data(filepath: str, values: List[float]) -> None:
    logger = logging.getLogger("statscli")
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() == ".json":
            path.write_text(json.dumps(values, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            content = "\n".join(f"{v:.10g}" for v in values)
            if values:
                content += "\n"
            path.write_text(content, encoding="utf-8")
        logger.info(f"Результат сохранён: {path} ({len(values)} значений)")
    except PermissionError:
        logger.error(f"Нет прав на запись: {path}")
        sys.exit(2)
    except OSError as exc:
        logger.error(f"Ошибка записи: {exc}")
        sys.exit(2)


def mode_process(data: List[float], args: argparse.Namespace) -> List[float]:
    logger = logging.getLogger("statscli")
    transforms = build_transforms(args)
    if not transforms:
        logger.warning("Трансформеры не заданы — возвращаю исходные данные")
        return data
    result = StatsPipeline(transforms).process(data)
    logger.info(f"process: {len(data)} -> {len(result)} значений")
    return result


def mode_analyze(data: List[float], args: argparse.Namespace) -> List[float]:
    logger = logging.getLogger("statscli")
    dataset = Dataset(data, name="Analysis")
    for t in build_transforms(args):
        dataset(t)
    logger.info(f"analyze: размер={len(dataset)}, история={dataset.history()}")
    print(f"Датасет: {dataset}")
    print(f"Количество: {len(dataset)}")
    print(f"История: {dataset.history()}")
    return dataset.data


def mode_stats(data: List[float], args: argparse.Namespace) -> List[float]:
    stats = compute_statistics(data)
    print("Статистика:")
    print(f"  Количество: {stats['count']}")
    if stats["count"] == 0:
        print("  Данные пусты.")
        return data
    print(f"  Мин: {stats['min']:.4f}")
    print(f"  Макс: {stats['max']:.4f}")
    print(f"  Среднее: {stats['mean']:.4f}")
    print(f"  Медиана: {stats['median']:.4f}")
    print(f"  Дисперсия: {stats['variance']:.4f}")
    print(f"  Стд. отклонение: {stats['std']:.4f}")
    print(f"  Размах: {stats['range']:.4f}")
    return data


def main() -> int:
    args = parse_args()
    logger = setup_logging(Path("data/app.log"), verbose=args.verbose)
    logger.info(f"Запуск stats-cli v{__version__}")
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

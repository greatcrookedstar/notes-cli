import sys
import time
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from statscli.analyzers import compute_statistics
from statscli.factories import (
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)
from statscli.pipeline import StatsPipeline

VALUES = [12.5, 15.3, 14.8, 100.0, 13.9, 14.2, 15.1, 13.5]
N = 10_000


def bench(label, func):
    elapsed = timeit.timeit(func, number=N)
    print(f"{label:<30} {elapsed:.4f} сек ({elapsed / N * 1000:.6f} мс/вызов)")


if __name__ == "__main__":
    print(f"timeit: {N} вызовов")
    bench("range_filter(10,20)", lambda: create_range_filter(10, 20)(VALUES))
    bench("outlier_filter(20)", lambda: create_outlier_filter(20)(VALUES))
    bench("normalizer(minmax)", lambda: create_normalizer("minmax")(VALUES))
    bench("compute_statistics", lambda: compute_statistics(VALUES))
    pipe = StatsPipeline([create_range_filter(10, 20), create_normalizer("minmax")])
    bench("StatsPipeline.process", lambda: pipe.process(VALUES))
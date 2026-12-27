import functools
import logging
import time
from typing import Callable


def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        logging.getLogger("statscli").debug(
            f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}"
        )
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last = None
            for i in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last = exc
                    logging.getLogger("statscli").warning(
                        f"[RETRY] {func.__name__}: {i + 1}/{times} — {exc}"
                    )
            raise last
        return wrapper
    return decorator


def measure_time(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logging.getLogger("statscli").debug(
            f"[TIME] {func.__name__}: {elapsed:.6f} сек"
        )
        return result
    return wrapper
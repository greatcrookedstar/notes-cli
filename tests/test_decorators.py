import logging
import pytest
from notescli.decorators import count_calls, log_calls, measure_time, retry


def test_log_calls_returns_result_and_logs(caplog):
    caplog.set_level(logging.DEBUG, logger="notescli")

    @log_calls
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
    assert "add" in caplog.text


def test_log_calls_preserves_metadata():
    @log_calls
    def my_func(x):
        """Doc."""
        return x

    assert my_func.__name__ == "my_func"
    assert my_func.__doc__ == "Doc."


def test_count_calls_increments_and_independent():
    @count_calls
    def f1():
        return 1

    @count_calls
    def f2():
        return 2

    f1()
    f1()
    f2()
    assert f1.call_count == 2
    assert f2.call_count == 1


def test_retry_succeeds_after_failures():
    attempts = 0

    @retry(times=3)
    def flaky():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ValueError("fail")
        return "OK"

    assert flaky() == "OK"
    assert attempts == 3


def test_retry_raises_after_all():
    @retry(times=2)
    def always_fail():
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        always_fail()


def test_measure_time_returns_result(caplog):
    caplog.set_level(logging.DEBUG, logger="notescli")

    @measure_time
    def slow(a, b):
        """Slow."""
        return a + b

    assert slow(1, 2) == 3
    assert slow.__name__ == "slow"
    assert "slow" in caplog.text
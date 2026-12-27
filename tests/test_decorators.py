import logging
import pytest
from statscli.decorators import count_calls, log_calls, measure_time, retry


def test_log_calls_returns_result_and_logs(caplog):
    caplog.set_level(logging.DEBUG, logger="statscli")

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
    def first():
        return 1

    @count_calls
    def second():
        return 2

    first()
    first()
    second()
    assert first.call_count == 2
    assert second.call_count == 1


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


def test_retry_raises_after_all_attempts():
    @retry(times=2)
    def always_fail():
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        always_fail()


def test_measure_time_returns_result_and_preserves_metadata(caplog):
    caplog.set_level(logging.DEBUG, logger="statscli")

    @measure_time
    def slow_add(a, b):
        """Медленное сложение."""
        return a + b

    assert slow_add(4, 6) == 10
    assert slow_add.__name__ == "slow_add"
    assert "slow_add" in caplog.text
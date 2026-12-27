import pytest
from statscli.factories import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)


def test_range_filter_keeps_values_in_range(clean_values):
    assert create_range_filter(10, 15)(clean_values) == [12.5, 14.8, 13.9, 14.2, 13.5]


def test_range_filter_empty_input(empty_values):
    assert create_range_filter(10, 20)(empty_values) == []


def test_range_filter_boundary_inclusive(clean_values):
    assert len(create_range_filter(12.5, 15.3)(clean_values)) == 7


def test_range_filter_invalid_bounds_raises():
    with pytest.raises(ValueError):
        create_range_filter(20, 10)


@pytest.mark.parametrize(
    "min_v, max_v, expected",
    [
        (10, 15, [12.5, 14.8, 13.9, 14.2, 13.5]),
        (14, 20, [15.3, 14.8, 14.2, 15.1]),
        (None, 14, [12.5, 13.9, 13.5]),
        (15, None, [15.3, 15.1]),
    ],
)
def test_range_filter_parametrized(clean_values, min_v, max_v, expected):
    assert create_range_filter(min_v, max_v)(clean_values) == expected


def test_outlier_filter_removes_outlier(sample_values):
    res = create_outlier_filter(20)(sample_values)
    assert 100.0 not in res
    assert len(res) == 7


def test_outlier_filter_empty(empty_values):
    assert create_outlier_filter(10)(empty_values) == []


def test_outlier_filter_invalid_threshold_raises():
    with pytest.raises(ValueError):
        create_outlier_filter(0)


def test_normalizer_minmax(clean_values):
    res = create_normalizer("minmax")(clean_values)
    assert min(res) == 0.0 and max(res) == 1.0


def test_normalizer_zscore(clean_values):
    res = create_normalizer("zscore")(clean_values)
    assert abs(sum(res) / len(res)) < 1e-9


def test_normalizer_constant_values_no_zero_division():
    vals = [5.0, 5.0, 5.0]
    assert create_normalizer("minmax")(vals) == [0.0, 0.0, 0.0]
    assert create_normalizer("zscore")(vals) == [0.0, 0.0, 0.0]


def test_normalizer_invalid_method_raises():
    with pytest.raises(ValueError):
        create_normalizer("median")


def test_pipeline_applies_transforms_in_order(clean_values):
    pipe = create_pipeline([create_range_filter(10, 15), create_normalizer("minmax")])
    res = pipe(clean_values)
    assert len(res) == 5
    assert min(res) == 0.0 and max(res) == 1.0


def test_pipeline_without_transforms_returns_copy(clean_values):
    res = create_pipeline([])(clean_values)
    assert res == clean_values and res is not clean_values


def test_factories_are_independent(clean_values):
    f1 = create_range_filter(10, 15)
    f2 = create_range_filter(14, 20)
    assert f1(clean_values) != f2(clean_values)
    assert clean_values == [12.5, 15.3, 14.8, 13.9, 14.2, 15.1, 13.5]
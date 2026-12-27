from statscli.factories import create_normalizer, create_outlier_filter, create_range_filter
from statscli.pipeline import StatsPipeline


def test_stats_pipeline_process(sample_values):
    pipe = StatsPipeline([create_range_filter(10, 20), create_normalizer("minmax")])
    res = pipe.process(sample_values)
    assert len(res) == 7
    assert min(res) == 0.0 and max(res) == 1.0


def test_stats_pipeline_len_and_iter():
    ops = [create_range_filter(10, 20), create_outlier_filter(10)]
    pipe = StatsPipeline(ops)
    assert len(pipe) == 2
    assert list(pipe) == ops


def test_stats_pipeline_empty_returns_copy(clean_values):
    pipe = StatsPipeline([])
    res = pipe.process(clean_values)
    assert res == clean_values and res is not clean_values
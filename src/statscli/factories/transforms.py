from typing import Callable, List, Optional


def create_range_filter(
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
) -> Callable[[List[float]], List[float]]:
    if min_value is not None and max_value is not None and min_value > max_value:
        raise ValueError("min_value > max_value")

    def filt(values: List[float]) -> List[float]:
        res = list(values)
        if min_value is not None:
            res = [x for x in res if x >= min_value]
        if max_value is not None:
            res = [x for x in res if x <= max_value]
        return res

    filt.custom_name = f"range_filter({min_value}, {max_value})"
    return filt


def create_outlier_filter(threshold: float) -> Callable[[List[float]], List[float]]:
    if threshold <= 0:
        raise ValueError("threshold <= 0")

    def filt(values: List[float]) -> List[float]:
        if not values:
            return []
        mean = sum(values) / len(values)
        return [x for x in values if abs(x - mean) <= threshold]

    filt.custom_name = f"outlier_filter(±{threshold})"
    return filt


def create_normalizer(method: str) -> Callable[[List[float]], List[float]]:
    if method not in ("minmax", "zscore"):
        raise ValueError("method must be 'minmax' or 'zscore'")

    def norm(values: List[float]) -> List[float]:
        if not values:
            return []
        if method == "minmax":
            mn, mx = min(values), max(values)
            if mx == mn:
                return [0.0 for _ in values]
            return [(x - mn) / (mx - mn) for x in values]
        mean = sum(values) / len(values)
        var = sum((x - mean) ** 2 for x in values) / len(values)
        std = var ** 0.5
        if std == 0:
            return [0.0 for _ in values]
        return [(x - mean) / std for x in values]

    norm.custom_name = f"normalize({method})"
    return norm


def create_pipeline(transforms: List[Callable]) -> Callable[[List[float]], List[float]]:
    def pipe(values: List[float]) -> List[float]:
        res = list(values)
        for t in transforms:
            res = t(res)
        return res

    pipe.custom_name = "pipeline"
    return pipe
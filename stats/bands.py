"""Confidence bands for a metric time series via a rolling mean +/- t*SE.

The band at each point is a t-interval (see intervals.t_interval_mean) built
from the trailing `window` observations. This is intentionally simple (a
rolling t-interval, not a smoothed/kernel method) so the width of the band
at every point is traceable directly back to the sample size and spread of
the points that produced it.
"""
from __future__ import annotations

import math
from collections import namedtuple
from typing import List, Sequence

from .intervals import t_interval_mean
from .util import stdev, t_ppf

BandPoint = namedtuple("BandPoint", ["index", "n", "mean", "lower", "upper", "half_width"])


def band_half_width(sample_stdev: float, n: int, alpha: float = 0.05) -> float:
    """Half-width of a t-interval for a mean, given the sample stdev and n
    directly (used by tests to check the widening-with-lower-n relationship
    without needing a full time series).
    """
    if n < 2:
        raise ValueError("need at least 2 observations")
    t_crit = t_ppf(1.0 - alpha / 2.0, n - 1)
    return t_crit * sample_stdev / math.sqrt(n)


def rolling_confidence_band(series: Sequence[float], window: int, alpha: float = 0.05) -> List[BandPoint]:
    """Compute a trailing-window confidence band for each point in `series`
    where a full window of `window` prior points (inclusive) is available.

    Points before the first full window are skipped (there is no honest way
    to build a t-interval from fewer than 2 observations, and a band from a
    tiny window is misleadingly narrow-looking if not clearly labeled, so we
    require the caller's chosen window size throughout).
    """
    if window < 2:
        raise ValueError("window must be >= 2")
    points: List[BandPoint] = []
    for i in range(window - 1, len(series)):
        chunk = series[i - window + 1 : i + 1]
        interval = t_interval_mean(chunk, alpha=alpha)
        half_width = interval.upper - interval.point
        points.append(BandPoint(i, window, interval.point, interval.lower, interval.upper, half_width))
    return points

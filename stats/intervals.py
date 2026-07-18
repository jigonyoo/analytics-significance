"""Confidence intervals: Wald and Wilson for proportions, t-interval for means.

All intervals are two-sided at confidence level (1 - alpha).
"""
from __future__ import annotations

import math
from collections import namedtuple
from typing import Sequence

from .util import mean, norm_ppf, stdev, t_ppf

Interval = namedtuple("Interval", ["point", "lower", "upper", "alpha", "method"])


def wald_ci_proportion(successes: int, n: int, alpha: float = 0.05) -> Interval:
    """Classic Wald interval: p_hat +/- z * sqrt(p_hat(1-p_hat)/n).

    Known to under-cover (true coverage below the nominal 1-alpha) for small
    n or p_hat near 0 or 1 -- included here for comparison, but the Wilson
    interval below is the one this sample recommends for reporting.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    p_hat = successes / n
    z = norm_ppf(1.0 - alpha / 2.0)
    half_width = z * math.sqrt(p_hat * (1.0 - p_hat) / n) if n > 0 else 0.0
    return Interval(p_hat, max(0.0, p_hat - half_width), min(1.0, p_hat + half_width), alpha, "wald")


def wilson_ci_proportion(successes: int, n: int, alpha: float = 0.05) -> Interval:
    """Wilson score interval -- better small-sample / extreme-p coverage than
    Wald. This is the interval this sample's report.py uses by default.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    p_hat = successes / n
    z = norm_ppf(1.0 - alpha / 2.0)
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p_hat + z2 / (2 * n)) / denom
    half_width = (z * math.sqrt((p_hat * (1.0 - p_hat) / n) + (z2 / (4 * n * n)))) / denom
    return Interval(p_hat, max(0.0, center - half_width), min(1.0, center + half_width), alpha, "wilson")


def two_proportion_wald_ci(x_a: int, n_a: int, x_b: int, n_b: int, alpha: float = 0.05) -> Interval:
    """Wald confidence interval for the DIFFERENCE p_b - p_a, using the
    unpooled standard error (each arm's own variance). Unpooled is the
    standard choice for a CI on the difference -- pooling the variance is
    only appropriate for the null-hypothesis test itself (see
    tests.two_proportion_ztest), since a CI should reflect each arm's own
    uncertainty rather than assume the null is true.
    """
    if n_a <= 0 or n_b <= 0:
        raise ValueError("group sizes must be positive")
    p_a, p_b = x_a / n_a, x_b / n_b
    diff = p_b - p_a
    se = math.sqrt(p_a * (1.0 - p_a) / n_a + p_b * (1.0 - p_b) / n_b)
    z = norm_ppf(1.0 - alpha / 2.0)
    half_width = z * se
    return Interval(diff, diff - half_width, diff + half_width, alpha, "wald_diff")


def welch_diff_ci(sample_a: Sequence[float], sample_b: Sequence[float], alpha: float = 0.05) -> Interval:
    """Confidence interval for the difference of two means (mean_b - mean_a)
    using the same Welch-Satterthwaite standard error / degrees of freedom
    as `tests.welch_ttest`, so the CI and the hypothesis test are always
    consistent with each other.
    """
    n_a, n_b = len(sample_a), len(sample_b)
    if n_a < 2 or n_b < 2:
        raise ValueError("each sample needs at least 2 observations")
    m_a, m_b = mean(sample_a), mean(sample_b)
    v_a, v_b = stdev(sample_a) ** 2, stdev(sample_b) ** 2
    se2 = v_a / n_a + v_b / n_b
    se = math.sqrt(se2)
    diff = m_b - m_a
    if se == 0.0:
        df = n_a + n_b - 2
    else:
        num = se2 ** 2
        den = (v_a / n_a) ** 2 / (n_a - 1) + (v_b / n_b) ** 2 / (n_b - 1)
        df = num / den if den > 0 else (n_a + n_b - 2)
    t_crit = t_ppf(1.0 - alpha / 2.0, df)
    half_width = t_crit * se
    return Interval(diff, diff - half_width, diff + half_width, alpha, "welch_diff")


def t_interval_mean(sample: Sequence[float], alpha: float = 0.05) -> Interval:
    """t-interval for a sample mean, using the sample standard deviation and
    n-1 degrees of freedom. Assumes the sampling distribution of the mean is
    approximately normal (holds by the CLT for reasonably large n, or exactly
    if the underlying data is normal).
    """
    n = len(sample)
    if n < 2:
        raise ValueError("need at least 2 observations")
    m = mean(sample)
    s = stdev(sample)
    df = n - 1
    t_crit = t_ppf(1.0 - alpha / 2.0, df)
    half_width = t_crit * s / math.sqrt(n)
    return Interval(m, m - half_width, m + half_width, alpha, "t")

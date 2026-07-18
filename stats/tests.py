"""Hypothesis tests: two-proportion z-test and Welch's t-test.

Both return a `TestResult` namedtuple that carries the effect size, the raw
p-value, and the pieces needed to build a confidence interval -- on purpose,
so a "not significant" result is never reported without also surfacing the
effect estimate next to it.
"""
from __future__ import annotations

import math
from collections import namedtuple
from typing import Sequence

from .util import mean, norm_cdf, stdev, t_cdf, variance

TestResult = namedtuple(
    "TestResult",
    [
        "name",       # test name, e.g. "two_proportion_z"
        "effect",     # point estimate of the effect (difference)
        "statistic",  # z or t statistic
        "df",         # degrees of freedom (None for the z-test)
        "p_value",    # two-sided p-value
        "se",         # standard error used for the statistic
    ],
)


def two_proportion_ztest(success_a: int, n_a: int, success_b: int, n_b: int) -> TestResult:
    """Two-sided two-proportion z-test.

    H0: p_a == p_b. Uses the pooled standard error under H0 for the test
    statistic (the textbook-standard choice, more powerful than the
    unpooled SE which we use instead for the companion confidence interval
    in intervals.py -- pooling only applies to the null-hypothesis test).

    Assumptions this test relies on (see README Limitations): independent
    Bernoulli trials within each group, group sizes large enough for the
    normal approximation to the binomial to be reasonable (a common rule of
    thumb is n*p and n*(1-p) both >= ~10 in each group).
    """
    if n_a <= 0 or n_b <= 0:
        raise ValueError("group sizes must be positive")
    p_a = success_a / n_a
    p_b = success_b / n_b
    p_pool = (success_a + success_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_a + 1.0 / n_b))
    diff = p_b - p_a
    if se_pool == 0.0:
        z = 0.0
    else:
        z = diff / se_pool
    p_value = 2.0 * (1.0 - norm_cdf(abs(z)))
    return TestResult(
        name="two_proportion_z",
        effect=diff,
        statistic=z,
        df=None,
        p_value=min(p_value, 1.0),
        se=se_pool,
    )


def welch_ttest(sample_a: Sequence[float], sample_b: Sequence[float]) -> TestResult:
    """Two-sided Welch's t-test (unequal-variance t-test).

    H0: mean_a == mean_b. Does not assume equal variances or equal sample
    sizes -- degrees of freedom are estimated via the Welch-Satterthwaite
    equation, which is itself an approximation (the true sampling
    distribution of the statistic is not exactly a t-distribution when
    variances differ, but Welch-Satterthwaite is the standard, well-studied
    correction and is what R's `t.test(var.equal=FALSE)` uses).
    """
    n_a, n_b = len(sample_a), len(sample_b)
    if n_a < 2 or n_b < 2:
        raise ValueError("each sample needs at least 2 observations")
    m_a, m_b = mean(sample_a), mean(sample_b)
    v_a, v_b = variance(sample_a), variance(sample_b)
    se2 = v_a / n_a + v_b / n_b
    se = math.sqrt(se2)
    diff = m_b - m_a
    if se == 0.0:
        t_stat = 0.0
        df = n_a + n_b - 2
    else:
        t_stat = diff / se
        num = se2 ** 2
        den = (v_a / n_a) ** 2 / (n_a - 1) + (v_b / n_b) ** 2 / (n_b - 1)
        df = num / den if den > 0 else (n_a + n_b - 2)
    p_value = 2.0 * (1.0 - t_cdf(abs(t_stat), df))
    return TestResult(
        name="welch_t",
        effect=diff,
        statistic=t_stat,
        df=df,
        p_value=min(p_value, 1.0),
        se=se,
    )

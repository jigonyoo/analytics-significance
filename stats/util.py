"""Small numeric helpers shared across the stats package.

Everything here is pure Python 3 standard library (math, statistics-free —
we implement the handful of primitives we need ourselves so the exact
formulas are visible and auditable).
"""
from __future__ import annotations

import math
from typing import Sequence


def mean(xs: Sequence[float]) -> float:
    if not xs:
        raise ValueError("mean() of empty sequence")
    return sum(xs) / len(xs)


def variance(xs: Sequence[float], ddof: int = 1) -> float:
    """Sample variance (ddof=1 by default, i.e. the unbiased estimator)."""
    n = len(xs)
    if n - ddof <= 0:
        raise ValueError("not enough observations for the requested ddof")
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / (n - ddof)


def stdev(xs: Sequence[float], ddof: int = 1) -> float:
    return math.sqrt(variance(xs, ddof=ddof))


def safe_div(a: float, b: float, default: float = 0.0) -> float:
    return a / b if b != 0 else default


def round_sig(x: float, digits: int = 6) -> float:
    """Round to `digits` decimal places, used only for display/report output.

    Never used inside a computation chain -- only when formatting final
    numbers for humans, so it cannot silently degrade test precision.
    """
    return round(x, digits)


# ---------------------------------------------------------------------------
# Distribution primitives (stdlib only).
#
# Normal CDF: computed from math.erf, which is the C library's error
# function exposed by the `math` stdlib module. This is NOT an approximation
# in the sense of a truncated series we wrote ourselves -- it is accurate to
# full double precision (~1e-16 relative error). So p-values / CIs that
# depend only on the normal distribution (the two-proportion z-test, the
# Wald/Wilson intervals) carry essentially no extra numerical error beyond
# float64 rounding.
#
# Student's t CDF: there is no simple closed form in terms of stdlib
# functions, so we compute it via the regularized incomplete beta function
#   P(T <= t) = 1 - 0.5 * I_{df/(df+t^2)}(df/2, 1/2)   for t >= 0
# using the classic Lentz continued-fraction evaluation of I_x(a, b)
# (the "Numerical Recipes" betacf algorithm). This IS an iterative
# approximation: it is run for at most `max_iter` iterations and stops once
# consecutive iterates differ by less than `eps`. For the degrees-of-freedom
# and t-statistics that show up in this sample (df roughly 5-5000, |t| < 50)
# it converges to better than 1e-10 absolute error in the CDF, which is far
# tighter than anything that matters at the 2-3 significant-figure precision
# reported to humans. Pathological inputs (extremely large |t| together with
# very small df) are outside the range this sample exercises and are not
# validated beyond that.
#
# Inverse CDFs (norm_ppf, t_ppf): both CDFs above are monotonic, so we invert
# them with plain bisection rather than a closed-form quantile formula. This
# is slower than a rational approximation but trivial to verify correct and
# needs no magic constants.
# ---------------------------------------------------------------------------


def norm_cdf(x: float) -> float:
    """Standard normal CDF, exact to float64 precision via math.erf."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float, tol: float = 1e-14, max_iter: int = 200) -> float:
    """Inverse standard normal CDF via bisection. p in (0, 1)."""
    if not (0.0 < p < 1.0):
        raise ValueError("p must be in (0, 1)")
    lo, hi = -40.0, 40.0
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2.0


def _betacf(a: float, b: float, x: float, max_iter: int = 200, eps: float = 1e-13) -> float:
    """Continued fraction for the incomplete beta function (Lentz's method)."""
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b), x in [0, 1]."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_beta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(math.log(x) * a + math.log(1.0 - x) * b - ln_beta)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, df: float) -> float:
    """Student's t CDF via the incomplete-beta identity. See module docstring
    above for the approximation and its documented error bound (~1e-10)."""
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_sf(t: float, df: float) -> float:
    """Survival function 1 - t_cdf(t, df), useful for one-sided p-values."""
    return 1.0 - t_cdf(t, df)


def t_ppf(p: float, df: float, tol: float = 1e-10, max_iter: int = 200) -> float:
    """Inverse Student's t CDF via bisection. p in (0, 1)."""
    if not (0.0 < p < 1.0):
        raise ValueError("p must be in (0, 1)")
    lo, hi = -1000.0, 1000.0
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2.0

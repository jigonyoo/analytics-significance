"""Minimum detectable effect (MDE) and honest post-hoc power notes.

Design philosophy for this module: "not significant" is not the same claim
as "no effect". If an experiment had 200 users per arm, it may simply have
been too small to detect anything but a huge effect. This module answers
"what effect size, if it existed, would this experiment have had a good
chance (`power`) of detecting?" -- both prospectively (for planning) and
retrospectively using the sample sizes actually collected.

We deliberately do NOT compute "observed/post-hoc power" (plugging the
observed effect size back into a power formula) -- that quantity is a
well-known statistical trap: it is a deterministic (if noisy) function of
the p-value and adds no new information, but is easy to misread as
independent evidence. See README Limitations.
"""
from __future__ import annotations

import math

from .util import norm_ppf


def minimum_detectable_effect(
    n1: int,
    n2: int,
    baseline_p: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> float:
    """Minimum detectable absolute difference in proportion for a
    two-proportion z-test with the given per-arm sample sizes.

    Approximation: uses the baseline proportion's variance p(1-p) for BOTH
    arms (i.e. assumes the true effect, whatever it is, is small enough
    not to noticeably change the variance term). This is the standard
    planning-stage approximation; it is not exact once the true effect is
    large. z_alpha/2 and z_power come from the exact (erf-based) normal
    quantile function, so the only approximation is this variance
    assumption, not the normal-distribution math itself.
    """
    if n1 <= 0 or n2 <= 0:
        raise ValueError("sample sizes must be positive")
    if not (0.0 < baseline_p < 1.0):
        raise ValueError("baseline_p must be strictly between 0 and 1")
    z_alpha = norm_ppf(1.0 - alpha / 2.0)
    z_power = norm_ppf(power)
    variance_term = baseline_p * (1.0 - baseline_p) * (1.0 / n1 + 1.0 / n2)
    return (z_alpha + z_power) * math.sqrt(variance_term)


def post_hoc_detectable_effect(
    n1: int,
    n2: int,
    baseline_p: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> float:
    """Same formula as `minimum_detectable_effect`, applied after the fact
    using the sample sizes an experiment actually collected. Framed
    separately so report.py can label it clearly: "given the data we
    collected, here is the smallest effect we had a reasonable chance of
    catching" -- this is what should accompany every non-significant result.
    """
    return minimum_detectable_effect(n1, n2, baseline_p, alpha=alpha, power=power)


def required_sample_size(
    effect: float,
    baseline_p: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> int:
    """Inverse of minimum_detectable_effect: per-arm n needed (assuming equal
    arm sizes) to detect an absolute effect of size `effect` with the given
    alpha/power. Returned n is rounded up (ceil) since sample sizes are
    integers and under-shooting the target power is the worse failure mode.
    """
    if effect <= 0:
        raise ValueError("effect must be positive")
    if not (0.0 < baseline_p < 1.0):
        raise ValueError("baseline_p must be strictly between 0 and 1")
    z_alpha = norm_ppf(1.0 - alpha / 2.0)
    z_power = norm_ppf(power)
    n = 2.0 * baseline_p * (1.0 - baseline_p) * ((z_alpha + z_power) / effect) ** 2
    return math.ceil(n)

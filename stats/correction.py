"""Multiple-comparison correction: Bonferroni and Benjamini-Hochberg (BH) FDR.

Both take a list of raw p-values from a *family* of comparisons run together
(e.g. every variant vs. control in one experiment, or many metrics tested at
once) and return adjusted p-values plus a reject/no-reject flag at `alpha`.
Running many tests and reporting whichever ones happen to clear p < 0.05
without correction is p-hacking; this module exists so the report.py output
cannot do that by accident.
"""
from __future__ import annotations

from collections import namedtuple
from typing import List, Sequence, Tuple

CorrectionResult = namedtuple("CorrectionResult", ["adjusted_p", "reject", "method", "alpha"])


def bonferroni(pvalues: Sequence[float], alpha: float = 0.05) -> CorrectionResult:
    """Bonferroni correction: adjusted_p_i = min(1, p_i * m).

    Controls the family-wise error rate (probability of >= 1 false
    positive across the whole family). Simple and safe, but conservative --
    power drops fast as the family grows.
    """
    m = len(pvalues)
    adjusted = [min(1.0, p * m) for p in pvalues]
    reject = [a <= alpha for a in adjusted]
    return CorrectionResult(adjusted, reject, "bonferroni", alpha)


def benjamini_hochberg(pvalues: Sequence[float], alpha: float = 0.05) -> CorrectionResult:
    """Benjamini-Hochberg step-up procedure controlling the false discovery
    rate (expected proportion of false positives *among the rejections*,
    not across the whole family) -- less conservative than Bonferroni, so it
    rejects more true effects at the cost of tolerating some false positives
    among the rejected set.

    Adjusted p-values (q-values) are computed as
        q_(i) = min_{j >= i} ( p_(j) * m / j )
    over p-values sorted ascending, which is the standard monotone
    (non-decreasing as the sorted p-value increases) BH adjustment.
    """
    m = len(pvalues)
    if m == 0:
        return CorrectionResult([], [], "benjamini_hochberg", alpha)
    order = sorted(range(m), key=lambda i: pvalues[i])
    ranked = [pvalues[i] for i in order]
    raw_q = [ranked[k] * m / (k + 1) for k in range(m)]

    # Enforce monotonicity: walk from the largest rank down to the smallest,
    # taking a running minimum, so q-values never decrease as the raw
    # p-value increases.
    q_sorted: List[float] = [0.0] * m
    running_min = 1.0
    for k in range(m - 1, -1, -1):
        running_min = min(running_min, raw_q[k])
        q_sorted[k] = min(running_min, 1.0)

    adjusted = [0.0] * m
    for rank_pos, orig_idx in enumerate(order):
        adjusted[orig_idx] = q_sorted[rank_pos]

    reject = [a <= alpha for a in adjusted]
    return CorrectionResult(adjusted, reject, "benjamini_hochberg", alpha)

"""Render comparison results as Markdown + CSV, with an explicit, honest
verdict string attached to every row.

Verdict rules (deliberately conservative):
  1. corrected p <= alpha           -> "Significant after correction"
  2. raw p <= alpha < corrected p    -> "Significant only before correction"
                                        (flag this as a likely false positive
                                        under multiple comparisons, NOT a
                                        real finding)
  3. otherwise                       -> "Not statistically significant" +
                                        the minimum detectable effect, so a
                                        reader cannot mistake "we didn't
                                        detect it" for "it doesn't exist"
"""
from __future__ import annotations

import csv
from collections import namedtuple
from typing import List, Optional, Sequence

ResultRow = namedtuple(
    "ResultRow",
    [
        "name",
        "metric_type",   # "proportion" or "mean"
        "n_a",
        "n_b",
        "effect",
        "ci_lower",
        "ci_upper",
        "ci_alpha",
        "p_raw",
        "p_bonferroni",
        "p_bh",
        "mde",
        "verdict",
    ],
)


def make_verdict(p_raw: float, p_corrected: float, alpha: float, mde: Optional[float]) -> str:
    if p_corrected <= alpha:
        return f"Significant after correction (corrected p={p_corrected:.4f} <= alpha={alpha})"
    if p_raw <= alpha:
        return (
            f"Significant BEFORE correction only (raw p={p_raw:.4f}) but NOT after "
            f"(corrected p={p_corrected:.4f}) -- treat as a likely false positive from "
            f"testing many comparisons, not a real finding"
        )
    mde_note = f"; MDE at this sample size was ~{mde:.4f}" if mde is not None else ""
    return (
        f"Not statistically significant (raw p={p_raw:.4f}). This is NOT evidence of "
        f"no effect -- it only means no effect larger than the noise floor was detected"
        f"{mde_note}"
    )


def build_row(
    name: str,
    metric_type: str,
    n_a: int,
    n_b: int,
    effect: float,
    ci_lower: float,
    ci_upper: float,
    ci_alpha: float,
    p_raw: float,
    p_bonferroni: float,
    p_bh: float,
    alpha: float,
    mde: Optional[float] = None,
) -> ResultRow:
    verdict = make_verdict(p_raw, p_bh, alpha, mde)
    return ResultRow(
        name, metric_type, n_a, n_b, effect, ci_lower, ci_upper, ci_alpha,
        p_raw, p_bonferroni, p_bh, mde, verdict,
    )


def write_csv(rows: Sequence[ResultRow], path: str) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(ResultRow._fields)
        for row in rows:
            writer.writerow(
                [
                    row.name,
                    row.metric_type,
                    row.n_a,
                    row.n_b,
                    f"{row.effect:.6f}",
                    f"{row.ci_lower:.6f}",
                    f"{row.ci_upper:.6f}",
                    row.ci_alpha,
                    f"{row.p_raw:.6f}",
                    f"{row.p_bonferroni:.6f}",
                    f"{row.p_bh:.6f}",
                    "" if row.mde is None else f"{row.mde:.6f}",
                    row.verdict,
                ]
            )


def _fmt(x: float) -> str:
    return f"{x:.4f}"


def render_markdown(rows: Sequence[ResultRow], alpha: float, notes: Sequence[str]) -> str:
    lines: List[str] = []
    lines.append("# A/B Significance Report")
    lines.append("")
    lines.append(
        "Every result below reports an effect size, a confidence interval, a raw "
        "p-value, and p-values corrected for multiple comparisons (Bonferroni and "
        "Benjamini-Hochberg/FDR) across the family it was tested in. The verdict "
        "column is deliberately literal: it never says \"no effect\" for a "
        "non-significant result, only \"not detected at this sample size\"."
    )
    lines.append("")
    lines.append(f"Family-wise alpha: {alpha}")
    lines.append("")
    lines.append("## Results")
    lines.append("")
    lines.append(
        "| Comparison | Type | n (A / B) | Effect | CI | raw p | Bonferroni p | BH p | Verdict |"
    )
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for row in rows:
        ci = f"[{_fmt(row.ci_lower)}, {_fmt(row.ci_upper)}]"
        lines.append(
            f"| {row.name} | {row.metric_type} | {row.n_a} / {row.n_b} | "
            f"{_fmt(row.effect)} | {ci} | {_fmt(row.p_raw)} | {_fmt(row.p_bonferroni)} | "
            f"{_fmt(row.p_bh)} | {row.verdict} |"
        )
    lines.append("")
    if notes:
        lines.append("## Notes")
        lines.append("")
        for note in notes:
            lines.append(f"- {note}")
        lines.append("")
    lines.append("## Methodology & Limitations")
    lines.append("")
    lines.append(
        "- Two-proportion comparisons use a two-proportion z-test (pooled SE under "
        "H0). The CI column for a proportion comparison is a Wald interval for the "
        "DIFFERENCE (unpooled SE, one term per arm). Per-arm confidence intervals "
        "for a single proportion (Wilson score, which has better small-n / extreme-p "
        "coverage than Wald) are implemented separately in stats/intervals.py and "
        "exercised in the test suite, but are not the ones shown in this table."
    )
    lines.append(
        "- Mean comparisons use Welch's t-test (does not assume equal variances); "
        "confidence intervals for a mean use a t-interval with n-1 degrees of freedom."
    )
    lines.append(
        "- Normal-distribution p-values/quantiles are computed from math.erf and are "
        "accurate to double-precision (~1e-16); Student's-t values come from a "
        "continued-fraction incomplete-beta evaluation accurate to roughly 1e-10 "
        "for the sample sizes used here -- see stats/util.py for the full derivation."
    )
    lines.append(
        "- Bonferroni controls the family-wise error rate (conservative); "
        "Benjamini-Hochberg controls the false discovery rate (less conservative). "
        "Both are computed over the full family of comparisons in this run, not "
        "just the ones that happen to look interesting."
    )
    lines.append(
        "- All intervals/tests assume independent observations within each arm and "
        "a large-enough sample for the normal approximation; they do not detect or "
        "correct for novelty effects, non-independence (e.g. repeat users), or "
        "sample-ratio mismatch -- those must be checked separately."
    )
    lines.append(
        "- \"Not statistically significant\" is reported together with the minimum "
        "detectable effect (MDE): the smallest true effect the test had a good "
        "chance of catching given its sample size. A non-significant result with a "
        "large MDE is weak evidence either way, not evidence of no effect."
    )
    lines.append(
        "- This report does not compute observed/post-hoc power (power computed "
        "from the observed effect) -- that statistic is a monotone function of the "
        "p-value and is widely considered misleading; see stats/power.py."
    )
    return "\n".join(lines) + "\n"

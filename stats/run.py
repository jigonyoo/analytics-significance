"""Orchestrates the full demo: generate data -> run tests/intervals/power ->
correct for multiple comparisons -> render report.md / results.csv /
run_summary.txt.

Deliberately has no wall-clock timestamps, random seeds derived from user
input, or other non-deterministic state, so calling `main()` twice with the
same output directory produces byte-identical files (checked by
tests/test_stats.py's determinism test via md5).
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.generate_experiments import generate_all  # noqa: E402
from stats.bands import rolling_confidence_band  # noqa: E402
from stats.correction import benjamini_hochberg, bonferroni  # noqa: E402
from stats.intervals import two_proportion_wald_ci  # noqa: E402
from stats.power import post_hoc_detectable_effect  # noqa: E402
from stats.report import build_row, render_markdown, write_csv  # noqa: E402
from stats.tests import two_proportion_ztest  # noqa: E402

ALPHA = 0.05
POWER = 0.80


def _proportion_comparison_row(name: str, x_a: int, n_a: int, x_b: int, n_b: int):
    test = two_proportion_ztest(x_a, n_a, x_b, n_b)
    ci = two_proportion_wald_ci(x_a, n_a, x_b, n_b, alpha=ALPHA)
    baseline_p = x_a / n_a
    mde = post_hoc_detectable_effect(n_a, n_b, baseline_p, alpha=ALPHA, power=POWER)
    return test, ci, mde


def build_all_rows(data: dict):
    """Returns (rows_without_correction_applied_yet -> then corrected, notes)."""
    comparisons = []  # list of (name, test, ci, mde)

    re = data["real_effect"]
    test, ci, mde = _proportion_comparison_row(
        "headline: control_vs_real_effect_variant",
        re["control"]["conversions"], re["control"]["n"],
        re["treatment"]["conversions"], re["treatment"]["n"],
    )
    comparisons.append(("headline: control_vs_real_effect_variant", test, ci, mde, re["control"]["n"], re["treatment"]["n"]))

    nv = data["null_variant"]
    test, ci, mde = _proportion_comparison_row(
        "headline: control_vs_null_variant",
        nv["control"]["conversions"], nv["control"]["n"],
        nv["treatment"]["conversions"], nv["treatment"]["n"],
    )
    comparisons.append(("headline: control_vs_null_variant", test, ci, mde, nv["control"]["n"], nv["treatment"]["n"]))

    for item in data["family"]:
        test, ci, mde = _proportion_comparison_row(
            item["name"], item["x_a"], item["n_a"], item["x_b"], item["n_b"]
        )
        comparisons.append((item["name"], test, ci, mde, item["n_a"], item["n_b"]))

    raw_pvalues = [c[1].p_value for c in comparisons]
    bonf = bonferroni(raw_pvalues, alpha=ALPHA)
    bh = benjamini_hochberg(raw_pvalues, alpha=ALPHA)

    rows = []
    for idx, (name, test, ci, mde, n_a, n_b) in enumerate(comparisons):
        rows.append(
            build_row(
                name=name,
                metric_type="proportion",
                n_a=n_a,
                n_b=n_b,
                effect=test.effect,
                ci_lower=ci.lower,
                ci_upper=ci.upper,
                ci_alpha=ALPHA,
                p_raw=test.p_value,
                p_bonferroni=bonf.adjusted_p[idx],
                p_bh=bh.adjusted_p[idx],
                alpha=ALPHA,
                mde=mde,
            )
        )

    naive_significant = sum(1 for p in raw_pvalues if p <= ALPHA)
    bh_significant = sum(bh.reject)
    bonf_significant = sum(bonf.reject)
    notes = [
        f"Family size for this run: {len(comparisons)} comparisons tested together at alpha={ALPHA}.",
        f"Naively significant (raw p <= {ALPHA}, no correction): {naive_significant} of {len(comparisons)}.",
        f"Significant after Bonferroni correction: {bonf_significant} of {len(comparisons)}.",
        f"Significant after Benjamini-Hochberg (FDR) correction: {bh_significant} of {len(comparisons)}.",
        "The gap between the naive count and the corrected counts is exactly the p-hacking "
        "risk of testing many comparisons and only reporting the ones that look significant.",
    ]
    return rows, notes


def build_band_summary(data: dict) -> str:
    series = data["metric_series"]
    wide_window = rolling_confidence_band(series, window=14, alpha=ALPHA)
    narrow_window = rolling_confidence_band(series, window=5, alpha=ALPHA)
    avg_wide = sum(p.half_width for p in wide_window) / len(wide_window)
    avg_narrow = sum(p.half_width for p in narrow_window) / len(narrow_window)
    lines = [
        "Confidence band demo (rolling window over the daily metric series):",
        f"  window=14 -> average half-width {avg_wide:.4f}",
        f"  window=5  -> average half-width {avg_narrow:.4f}",
        f"  narrower window (fewer points, lower effective n) produces a WIDER band: "
        f"{avg_narrow:.4f} > {avg_wide:.4f} = {avg_narrow > avg_wide}",
    ]
    return "\n".join(lines)


def main(output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)

    data = generate_all()
    rows, notes = build_all_rows(data)

    report_md = render_markdown(rows, ALPHA, notes)
    with open(os.path.join(output_dir, "significance_report.md"), "w") as f:
        f.write(report_md)

    write_csv(rows, os.path.join(output_dir, "results.csv"))

    band_summary = build_band_summary(data)
    summary_lines = [
        "A/B Significance & Confidence Bands -- run summary",
        "=" * 55,
        f"Seed (deterministic synthetic data): {data['seed']}",
        f"Alpha: {ALPHA}, target power for MDE: {POWER}",
        f"Total comparisons in family: {len(rows)}",
        "",
        band_summary,
        "",
        "See significance_report.md for the full per-comparison breakdown and",
        "results.csv for the machine-readable version.",
    ]
    with open(os.path.join(output_dir, "run_summary.txt"), "w") as f:
        f.write("\n".join(summary_lines) + "\n")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sample_output")
    main(os.path.abspath(out))

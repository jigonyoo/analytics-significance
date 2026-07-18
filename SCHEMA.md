# Data & Output Schema

## Synthetic input data (`data/generate_experiments.py: generate_all()`)

Returns a plain `dict`:

```
{
  "seed": int,

  "real_effect": {
    "control":   {"n": int, "conversions": int},
    "treatment": {"n": int, "conversions": int}
  },
  "null_variant": {
    "control":   {"n": int, "conversions": int},
    "treatment": {"n": int, "conversions": int}
  },

  "family": [
    {
      "name": str,          # e.g. "metric_01"
      "true_effect": float, # ground truth, for internal validation only --
                             # never fed into the statistics themselves
      "n_a": int, "x_a": int,
      "n_b": int, "x_b": int
    },
    ...
  ],

  "metric_series": [float, ...]   # one value per simulated day
}
```

All fields are plain ints/floats/strings/lists/dicts -- no custom objects --
so the structure round-trips through `json.dumps` if needed (see the
`__main__` block of `generate_experiments.py`).

## `stats.tests.TestResult` (namedtuple)

| field | meaning |
|---|---|
| `name` | `"two_proportion_z"` or `"welch_t"` |
| `effect` | point estimate of the effect (group B minus group A) |
| `statistic` | z or t statistic |
| `df` | degrees of freedom (`None` for the z-test) |
| `p_value` | two-sided p-value |
| `se` | standard error used to compute `statistic` |

## `stats.intervals.Interval` (namedtuple)

`(point, lower, upper, alpha, method)` -- `method` is one of `"wald"`,
`"wilson"`, `"t"`, `"wald_diff"`, `"welch_diff"`.

## `stats.correction.CorrectionResult` (namedtuple)

`(adjusted_p, reject, method, alpha)` -- `adjusted_p` and `reject` are lists
aligned index-for-index with the input p-value list.

## `stats.bands.BandPoint` (namedtuple)

`(index, n, mean, lower, upper, half_width)` -- one per point in a rolling
confidence band once a full window is available.

## `sample_output/results.csv` columns

```
name, metric_type, n_a, n_b, effect, ci_lower, ci_upper, ci_alpha,
p_raw, p_bonferroni, p_bh, mde, verdict
```

`metric_type` is `"proportion"` or `"mean"`. `mde` is blank if not computed
for that row. `verdict` is a free-text honest summary (see
`stats/report.py: make_verdict`).

## `sample_output/significance_report.md`

Human-readable Markdown: one row per comparison (same fields as the CSV,
formatted), a "Notes" section summarizing how many comparisons were naively
vs. correctly significant, and a fixed "Methodology & Limitations" section.

## `sample_output/run_summary.txt`

Plain-text run header: seed, alpha, power target, comparison count, and a
short confidence-band widening sanity check. No timestamps -- see
"Determinism" in `README.md`.

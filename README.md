# A/B Significance & Confidence Bands

Runs significance testing for A/B experiments and metric trends honestly: a
two-proportion z-test or Welch's t-test per comparison, Bonferroni and
Benjamini-Hochberg corrections for multiple comparisons, Wald/Wilson and
t-intervals, minimum detectable effect and required sample size, and a
rolling confidence band for a metric time series. Every report row carries a
corrected p-value next to the raw one and every non-significant row carries
the minimum detectable effect next to the verdict, so "not significant" is
never quietly translated into "no effect." It is implemented from scratch in
the pure Python 3 standard library -- no scipy, no numpy, no pandas, no
network calls -- with the approximation error of each distribution
primitive documented under Limitations.

## Why this exists

The single most common way A/B testing goes wrong in practice is not a
math error -- it's overclaiming: running many comparisons and reporting
only the ones under p=0.05, or treating a non-significant result as proof
an experiment "didn't work" when it may simply have been underpowered. This
sample is built specifically to make both mistakes hard to make by
accident: every report row carries a corrected p-value next to the raw one,
and every non-significant row carries the minimum detectable effect (MDE)
next to the verdict.

## What's inside

```
stats/
  util.py        distribution primitives (normal CDF via math.erf, Student's
                 t CDF via a continued-fraction incomplete-beta evaluation,
                 and their inverses via bisection)
  tests.py       two-proportion z-test, Welch's t-test
  intervals.py   Wald + Wilson CIs for proportions, t-interval for means,
                 CIs for the difference between two proportions/means
  correction.py  Bonferroni (family-wise error rate) and
                 Benjamini-Hochberg (false discovery rate)
  power.py       minimum detectable effect (MDE), required sample size,
                 post-hoc "what could we even have detected"
  bands.py       rolling confidence band for a metric time series
  report.py      renders Markdown + CSV with an explicit, literal verdict
                 per comparison
  run.py         orchestrates the full pipeline end to end
data/
  generate_experiments.py   deterministic synthetic data (seeded, stdlib
                             `random` only): a real-effect variant, a null
                             variant, a 30-comparison family, and a daily
                             metric series
tests/
  test_stats.py  25 unittest tests
run_demo.py      writes sample_output/
SCHEMA.md        data structures in/out
```

## Running it

```
python3 run_demo.py
python3 -m unittest discover -s tests -v
```

or with Docker (no network access at runtime, by design):

```
docker compose up --build
```

`run_demo.py` writes three files to `sample_output/`:

- `significance_report.md` -- human-readable report, one row per comparison
- `results.csv` -- the same data, machine-readable
- `run_summary.txt` -- a short run header (seed, alpha, power, comparison
  count, and a confidence-band sanity note)

## Determinism

All synthetic data comes from `random.Random(seed)` with a fixed seed, and
no output contains a wall-clock timestamp. Running `run_demo.py` twice
produces byte-identical files -- verified directly by an md5-hash comparison
test in `tests/test_stats.py`. `run_demo.py` only ever creates the output
directory (`os.makedirs(..., exist_ok=True)`) and overwrites files in place
(`open(path, "w")`); it never deletes the directory, so re-running it is
always safe.

## Limitations (read this before trusting any number here)

- **Approximated math, precisely documented.** Normal-distribution
  p-values/quantiles come from `math.erf` and are accurate to full
  double-precision (~1e-16). Student's-t values come from a
  continued-fraction evaluation of the incomplete beta function, iterated
  to convergence (documented error bound ~1e-10 for the degrees-of-freedom
  and t-statistics used in this sample). Both approximations are visible
  and commented in `stats/util.py` -- nothing is a black box.
- **"Not significant" is not "no effect."** Every non-significant row in
  the report is paired with its minimum detectable effect (MDE): the
  smallest true effect the comparison had a reasonable (80% by default)
  chance of detecting. A small sample with a large MDE simply cannot rule
  out a meaningful effect -- the report says so explicitly instead of
  implying the null hypothesis was "confirmed."
- **Multiple comparisons must be corrected, and this only corrects the ones
  it's told about.** Bonferroni and Benjamini-Hochberg are computed over
  whatever family of comparisons is passed to `stats/run.py` together. If a
  real analysis runs comparisons in separate scripts, or cherry-picks which
  ones to report, this correction cannot see or fix that -- correction has
  to happen across the true set of comparisons actually performed, not just
  the ones a report happens to include.
- **No post-hoc / observed power.** This sample deliberately does not
  compute "power given the observed effect size" -- that number is a
  monotone (deterministic) function of the p-value and is well known to be
  statistically uninformative despite looking like independent evidence.
  See `stats/power.py` for the reasoning and what is computed instead.
- **Standard iid/normal-approximation assumptions, not verified.** The
  tests and intervals assume independent observations within each arm and
  a sample large enough for the normal approximation to the sampling
  distribution to hold (a common rule of thumb for proportions is
  n*p >= ~10 and n*(1-p) >= ~10 per arm). This code does not check those
  assumptions, detect sample-ratio mismatch, adjust for repeat users
  within an arm, or account for novelty/seasonality effects in an
  experiment's rollout. Verify those separately before trusting a result.
- **Rolling confidence bands are a simple trailing-window t-interval**, not
  a smoothed/kernel estimate or a state-space model. Band width at a point
  reflects only the spread and count of that window's own observations.
- **Synthetic data only.** `data/generate_experiments.py` produces
  reproducible fake data for demonstration; it is not fit to any real
  dataset and should not be used to draw conclusions about any actual
  product or experiment.
- **English-language / decimal-point formatting only** in the generated
  report and CSV (no locale handling).

## About this sample

This is sample #3 in a "Data Analytics" series (#1: an analytics ETL
pipeline, #2: scheduled reporting). This one demonstrates the statistics
dimension: not just "compute a p-value" but computing it *honestly* --
correcting for multiple comparisons, reporting confidence intervals and
minimum detectable effects alongside every verdict, and explicitly refusing
to translate "not significant" into "no effect."

## License
MIT -- see `LICENSE`.

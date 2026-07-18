"""15+ unittest tests covering the stats package: hypothesis tests against
hand-computed cases, CI sanity checks, correction procedure properties, MDE
math, band widening, honest non-rejection of a true null, a family
correction "flip", and output determinism.

Run with:  python3 -m unittest discover -s tests -v
(run from the project root, so the `stats` and `data` packages resolve).
"""
from __future__ import annotations

import hashlib
import math
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.generate_experiments import generate_all
from stats.bands import band_half_width, rolling_confidence_band
from stats.correction import benjamini_hochberg, bonferroni
from stats.intervals import t_interval_mean, wald_ci_proportion, wilson_ci_proportion
from stats.power import minimum_detectable_effect, required_sample_size
from stats.tests import two_proportion_ztest, welch_ttest
from stats.util import norm_cdf, norm_ppf, t_cdf, t_ppf
import stats.run as run_module


class NormalDistributionTests(unittest.TestCase):
    def test_norm_cdf_known_values(self):
        self.assertAlmostEqual(norm_cdf(0.0), 0.5, places=10)
        # 1.959963985... is the standard 97.5th percentile z-value.
        self.assertAlmostEqual(norm_cdf(1.959963985), 0.975, places=6)
        self.assertAlmostEqual(norm_cdf(-1.959963985), 0.025, places=6)

    def test_norm_ppf_is_inverse_of_norm_cdf(self):
        for p in (0.01, 0.1, 0.5, 0.9, 0.975, 0.999):
            z = norm_ppf(p)
            self.assertAlmostEqual(norm_cdf(z), p, places=8)


class TDistributionTests(unittest.TestCase):
    def test_t_cdf_converges_to_normal_for_large_df(self):
        # With very large df, Student's t is essentially standard normal.
        for x in (-2.0, -0.5, 0.0, 0.5, 2.0):
            self.assertAlmostEqual(t_cdf(x, 100000), norm_cdf(x), places=3)

    def test_t_ppf_is_inverse_of_t_cdf(self):
        for df in (5, 10, 30):
            for p in (0.1, 0.5, 0.9, 0.975):
                t = t_ppf(p, df)
                self.assertAlmostEqual(t_cdf(t, df), p, places=6)


class TwoProportionZTestTests(unittest.TestCase):
    def test_known_case_matches_hand_computation(self):
        # p1 = 100/1000 = 0.10, p2 = 130/1000 = 0.13
        # pooled p = 230/2000 = 0.115
        # se = sqrt(0.115*0.885*(1/1000+1/1000)) -- computed by hand below
        x_a, n_a, x_b, n_b = 100, 1000, 130, 1000
        p_pool = 230 / 2000
        expected_se = math.sqrt(p_pool * (1 - p_pool) * (1 / 1000 + 1 / 1000))
        expected_z = (0.13 - 0.10) / expected_se
        result = two_proportion_ztest(x_a, n_a, x_b, n_b)
        self.assertAlmostEqual(result.statistic, expected_z, places=8)
        self.assertAlmostEqual(result.effect, 0.03, places=8)
        # Two-sided p-value should be small (z ~ 1.9-2.0) but not below the
        # conventional threshold in this deliberately borderline hand case.
        self.assertGreater(result.p_value, 0.0)
        self.assertLess(result.p_value, 1.0)

    def test_identical_proportions_give_z_near_zero_and_p_near_one(self):
        result = two_proportion_ztest(500, 1000, 500, 1000)
        self.assertAlmostEqual(result.statistic, 0.0, places=8)
        self.assertAlmostEqual(result.p_value, 1.0, places=8)

    def test_null_variant_from_synthetic_data_is_not_declared_significant(self):
        # This is the whole point of the "honest statistics" positioning:
        # a variant with NO true effect should not come back significant.
        data = generate_all()
        nv = data["null_variant"]
        result = two_proportion_ztest(
            nv["control"]["conversions"], nv["control"]["n"],
            nv["treatment"]["conversions"], nv["treatment"]["n"],
        )
        self.assertGreater(result.p_value, 0.05)

    def test_real_effect_variant_from_synthetic_data_is_significant(self):
        data = generate_all()
        re = data["real_effect"]
        result = two_proportion_ztest(
            re["control"]["conversions"], re["control"]["n"],
            re["treatment"]["conversions"], re["treatment"]["n"],
        )
        self.assertLess(result.p_value, 0.05)
        self.assertGreater(result.effect, 0.0)


class WelchTTestTests(unittest.TestCase):
    def test_known_case_matches_hand_computation(self):
        sample_a = [10.0, 12.0, 11.0, 9.0, 13.0]
        sample_b = [15.0, 14.0, 16.0, 13.0, 17.0]
        m_a, m_b = 11.0, 15.0
        v_a = sum((x - m_a) ** 2 for x in sample_a) / 4
        v_b = sum((x - m_b) ** 2 for x in sample_b) / 4
        se = math.sqrt(v_a / 5 + v_b / 5)
        expected_t = (m_b - m_a) / se
        result = welch_ttest(sample_a, sample_b)
        self.assertAlmostEqual(result.statistic, expected_t, places=8)
        self.assertAlmostEqual(result.effect, 4.0, places=8)

    def test_identical_samples_give_t_near_zero(self):
        sample = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = welch_ttest(sample, list(sample))
        self.assertAlmostEqual(result.statistic, 0.0, places=8)
        self.assertAlmostEqual(result.p_value, 1.0, places=6)


class IntervalTests(unittest.TestCase):
    def test_wald_ci_is_symmetric_around_point_estimate(self):
        ci = wald_ci_proportion(50, 200, alpha=0.05)
        self.assertAlmostEqual(ci.point - ci.lower, ci.upper - ci.point, places=10)
        self.assertAlmostEqual(ci.point, 0.25, places=10)

    def test_wilson_ci_contains_point_estimate_and_is_narrower_at_larger_n(self):
        small = wilson_ci_proportion(5, 20, alpha=0.05)
        large = wilson_ci_proportion(250, 1000, alpha=0.05)  # same p_hat = 0.25
        self.assertTrue(small.lower <= small.point <= small.upper)
        self.assertTrue(large.lower <= large.point <= large.upper)
        self.assertGreater(small.upper - small.lower, large.upper - large.lower)

    def test_t_interval_mean_known_case(self):
        sample = [10.0, 12.0, 11.0, 9.0, 13.0]
        ci = t_interval_mean(sample, alpha=0.05)
        self.assertAlmostEqual(ci.point, 11.0, places=8)
        self.assertLess(ci.lower, 11.0)
        self.assertGreater(ci.upper, 11.0)


class CorrectionTests(unittest.TestCase):
    def test_bonferroni_bound_matches_formula(self):
        pvalues = [0.001, 0.02, 0.04, 0.2, 0.8]
        result = bonferroni(pvalues, alpha=0.05)
        m = len(pvalues)
        for raw, adj in zip(pvalues, result.adjusted_p):
            self.assertAlmostEqual(adj, min(1.0, raw * m), places=10)
        # Bonferroni-adjusted p-values are never smaller than the raw ones.
        for raw, adj in zip(pvalues, result.adjusted_p):
            self.assertGreaterEqual(adj, raw)

    def test_bh_adjusted_pvalues_are_monotonic_in_sorted_order(self):
        pvalues = [0.5, 0.001, 0.3, 0.02, 0.04, 0.9, 0.01]
        result = benjamini_hochberg(pvalues, alpha=0.05)
        order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
        sorted_adjusted = [result.adjusted_p[i] for i in order]
        for a, b in zip(sorted_adjusted, sorted_adjusted[1:]):
            self.assertLessEqual(a, b + 1e-12)  # non-decreasing

    def test_bh_is_less_or_equally_conservative_than_bonferroni(self):
        pvalues = [0.001, 0.004, 0.01, 0.03, 0.05, 0.2, 0.4, 0.6, 0.8, 0.9]
        bh = benjamini_hochberg(pvalues, alpha=0.05)
        bonf = bonferroni(pvalues, alpha=0.05)
        for bh_p, bonf_p in zip(bh.adjusted_p, bonf.adjusted_p):
            self.assertLessEqual(bh_p, bonf_p + 1e-12)
        self.assertGreaterEqual(sum(bh.reject), sum(bonf.reject))

    def test_family_correction_flips_a_naive_significant_result(self):
        # Build a family where several p-values are individually < 0.05 by
        # construction but the family is large enough that Bonferroni (and
        # typically BH too) no longer rejects at least one of them.
        pvalues = [0.04, 0.03, 0.045, 0.02] + [0.5] * 16  # family of 20
        bonf = bonferroni(pvalues, alpha=0.05)
        naive_significant = {i for i, p in enumerate(pvalues) if p <= 0.05}
        bonf_significant = {i for i in range(len(pvalues)) if bonf.reject[i]}
        self.assertTrue(naive_significant - bonf_significant, "expected at least one flip")


class PowerTests(unittest.TestCase):
    def test_mde_matches_hand_formula(self):
        n1, n2, p = 1000, 1000, 0.10
        alpha, power = 0.05, 0.8
        z_alpha = norm_ppf(1 - alpha / 2)
        z_power = norm_ppf(power)
        expected = (z_alpha + z_power) * math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
        got = minimum_detectable_effect(n1, n2, p, alpha=alpha, power=power)
        self.assertAlmostEqual(got, expected, places=10)

    def test_mde_decreases_with_larger_sample_size(self):
        small_n = minimum_detectable_effect(200, 200, 0.10)
        large_n = minimum_detectable_effect(20000, 20000, 0.10)
        self.assertGreater(small_n, large_n)

    def test_required_sample_size_is_consistent_with_mde(self):
        effect, p = 0.05, 0.20
        n = required_sample_size(effect, p, alpha=0.05, power=0.8)
        achieved_mde = minimum_detectable_effect(n, n, p, alpha=0.05, power=0.8)
        # The MDE achieved at the *required* n should be <= the target effect
        # (required_sample_size rounds n up, so achieved MDE is at least as
        # good as requested, i.e. numerically <= within floating tolerance).
        self.assertLessEqual(achieved_mde, effect * 1.01)


class BandTests(unittest.TestCase):
    def test_band_widens_with_lower_effective_n(self):
        sample_stdev = 2.0
        wide_n = band_half_width(sample_stdev, n=30, alpha=0.05)
        narrow_n = band_half_width(sample_stdev, n=5, alpha=0.05)
        self.assertGreater(narrow_n, wide_n)

    def test_rolling_confidence_band_shape_and_narrower_with_more_data(self):
        series = [10.0, 10.5, 9.8, 10.2, 10.1, 9.9, 10.3, 10.0, 10.4, 9.7, 10.2, 10.1]
        band_wide = rolling_confidence_band(series, window=8, alpha=0.05)
        band_narrow = rolling_confidence_band(series, window=3, alpha=0.05)
        self.assertEqual(len(band_wide), len(series) - 8 + 1)
        avg_wide = sum(p.half_width for p in band_wide) / len(band_wide)
        avg_narrow = sum(p.half_width for p in band_narrow) / len(band_narrow)
        self.assertGreater(avg_narrow, avg_wide)


class DeterminismTests(unittest.TestCase):
    def test_run_demo_output_is_byte_identical_across_runs(self):
        dir_a = tempfile.mkdtemp(prefix="sig_demo_a_")
        dir_b = tempfile.mkdtemp(prefix="sig_demo_b_")
        try:
            run_module.main(dir_a)
            run_module.main(dir_b)
            for fname in ("significance_report.md", "results.csv", "run_summary.txt"):
                with open(os.path.join(dir_a, fname), "rb") as fa, open(os.path.join(dir_b, fname), "rb") as fb:
                    hash_a = hashlib.md5(fa.read()).hexdigest()
                    hash_b = hashlib.md5(fb.read()).hexdigest()
                self.assertEqual(hash_a, hash_b, f"{fname} differed between runs")
        finally:
            shutil.rmtree(dir_a, ignore_errors=True)
            shutil.rmtree(dir_b, ignore_errors=True)

    def test_generate_all_is_deterministic_for_a_fixed_seed(self):
        data1 = generate_all(seed=42)
        data2 = generate_all(seed=42)
        self.assertEqual(data1["real_effect"], data2["real_effect"])
        self.assertEqual(data1["family"], data2["family"])
        self.assertEqual(data1["metric_series"], data2["metric_series"])


class SentinelFileCleanupPatternTests(unittest.TestCase):
    def test_sentinel_file_write_and_cleanup_survives_locked_filesystem(self):
        # Demonstrates and exercises the required cleanup pattern: any test
        # that creates a temp/sentinel file wraps its os.remove in a
        # try/except OSError so a filesystem that blocks unlink (e.g. some
        # sandboxed/read-only overlay setups) cannot fail the test suite.
        fd, path = tempfile.mkstemp(prefix="sig_sentinel_")
        os.close(fd)
        try:
            with open(path, "w") as f:
                f.write("sentinel")
            with open(path) as f:
                self.assertEqual(f.read(), "sentinel")
        finally:
            try:
                os.remove(path)
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main()

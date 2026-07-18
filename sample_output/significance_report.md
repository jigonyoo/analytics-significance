# A/B Significance Report

Every result below reports an effect size, a confidence interval, a raw p-value, and p-values corrected for multiple comparisons (Bonferroni and Benjamini-Hochberg/FDR) across the family it was tested in. The verdict column is deliberately literal: it never says "no effect" for a non-significant result, only "not detected at this sample size".

Family-wise alpha: 0.05

## Results

| Comparison | Type | n (A / B) | Effect | CI | raw p | Bonferroni p | BH p | Verdict |
|---|---|---|---|---|---|---|---|---|
| headline: control_vs_real_effect_variant | proportion | 4000 / 4000 | 0.0265 | [0.0126, 0.0404] | 0.0002 | 0.0061 | 0.0061 | Significant after correction (corrected p=0.0061 <= alpha=0.05) |
| headline: control_vs_null_variant | proportion | 4000 / 4000 | 0.0010 | [-0.0119, 0.0139] | 0.8796 | 1.0000 | 0.8796 | Not statistically significant (raw p=0.8796). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0185 |
| metric_01 | proportion | 350 / 350 | 0.0800 | [0.0146, 0.1454] | 0.0170 | 0.5424 | 0.1356 | Significant BEFORE correction only (raw p=0.0170) but NOT after (corrected p=0.1356) -- treat as a likely false positive from testing many comparisons, not a real finding |
| metric_02 | proportion | 350 / 350 | 0.1114 | [0.0464, 0.1765] | 0.0009 | 0.0276 | 0.0138 | Significant after correction (corrected p=0.0138 <= alpha=0.05) |
| metric_03 | proportion | 350 / 350 | 0.0914 | [0.0283, 0.1546] | 0.0048 | 0.1534 | 0.0511 | Significant BEFORE correction only (raw p=0.0048) but NOT after (corrected p=0.0511) -- treat as a likely false positive from testing many comparisons, not a real finding |
| metric_04 | proportion | 350 / 350 | 0.0057 | [-0.0542, 0.0656] | 0.8517 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.8517). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0852 |
| metric_05 | proportion | 350 / 350 | 0.0086 | [-0.0485, 0.0657] | 0.7686 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7686). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0809 |
| metric_06 | proportion | 350 / 350 | -0.0600 | [-0.1214, 0.0014] | 0.0559 | 1.0000 | 0.2983 | Not statistically significant (raw p=0.0559). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0919 |
| metric_07 | proportion | 350 / 350 | -0.0171 | [-0.0776, 0.0433] | 0.5786 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.5786). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0877 |
| metric_08 | proportion | 350 / 350 | 0.0086 | [-0.0502, 0.0674] | 0.7750 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7750). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0833 |
| metric_09 | proportion | 350 / 350 | -0.0171 | [-0.0730, 0.0387] | 0.5474 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.5474). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0814 |
| metric_10 | proportion | 350 / 350 | -0.0714 | [-0.1327, -0.0101] | 0.0229 | 0.7315 | 0.1463 | Significant BEFORE correction only (raw p=0.0229) but NOT after (corrected p=0.1463) -- treat as a likely false positive from testing many comparisons, not a real finding |
| metric_11 | proportion | 350 / 350 | 0.0171 | [-0.0427, 0.0770] | 0.5748 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.5748). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0843 |
| metric_12 | proportion | 350 / 350 | 0.0286 | [-0.0297, 0.0868] | 0.3367 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.3367). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0809 |
| metric_13 | proportion | 350 / 350 | 0.0086 | [-0.0535, 0.0706] | 0.7867 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7867). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0881 |
| metric_14 | proportion | 350 / 350 | 0.0200 | [-0.0394, 0.0794] | 0.5095 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.5095). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0833 |
| metric_15 | proportion | 350 / 350 | 0.0200 | [-0.0371, 0.0771] | 0.4924 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.4924). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0798 |
| metric_16 | proportion | 350 / 350 | -0.0229 | [-0.0850, 0.0393] | 0.4715 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.4715). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0904 |
| metric_17 | proportion | 350 / 350 | -0.0086 | [-0.0677, 0.0505] | 0.7762 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7762). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0852 |
| metric_18 | proportion | 350 / 350 | -0.0143 | [-0.0769, 0.0483] | 0.6548 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.6548). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0904 |
| metric_19 | proportion | 350 / 350 | -0.0114 | [-0.0694, 0.0465] | 0.6991 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.6991). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0838 |
| metric_20 | proportion | 350 / 350 | 0.0057 | [-0.0522, 0.0637] | 0.8468 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.8468). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0824 |
| metric_21 | proportion | 350 / 350 | 0.0114 | [-0.0491, 0.0719] | 0.7112 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7112). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0856 |
| metric_22 | proportion | 350 / 350 | 0.0143 | [-0.0457, 0.0743] | 0.6410 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.6410). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0847 |
| metric_23 | proportion | 350 / 350 | -0.0486 | [-0.1052, 0.0081] | 0.0934 | 1.0000 | 0.4270 | Not statistically significant (raw p=0.0934). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0852 |
| metric_24 | proportion | 350 / 350 | 0.0086 | [-0.0508, 0.0680] | 0.7774 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7774). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0843 |
| metric_25 | proportion | 350 / 350 | -0.0486 | [-0.1105, 0.0134] | 0.1251 | 1.0000 | 0.5006 | Not statistically significant (raw p=0.1251). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0919 |
| metric_26 | proportion | 350 / 350 | -0.0114 | [-0.0719, 0.0491] | 0.7112 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.7112). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0873 |
| metric_27 | proportion | 350 / 350 | -0.0200 | [-0.0797, 0.0397] | 0.5117 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.5117). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0869 |
| metric_28 | proportion | 350 / 350 | -0.0343 | [-0.0953, 0.0267] | 0.2713 | 1.0000 | 0.8682 | Not statistically significant (raw p=0.2713). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0897 |
| metric_29 | proportion | 350 / 350 | -0.0057 | [-0.0647, 0.0532] | 0.8493 | 1.0000 | 0.8791 | Not statistically significant (raw p=0.8493). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0847 |
| metric_30 | proportion | 350 / 350 | -0.0343 | [-0.0911, 0.0226] | 0.2378 | 1.0000 | 0.8454 | Not statistically significant (raw p=0.2378). This is NOT evidence of no effect -- it only means no effect larger than the noise floor was detected; MDE at this sample size was ~0.0843 |

## Notes

- Family size for this run: 32 comparisons tested together at alpha=0.05.
- Naively significant (raw p <= 0.05, no correction): 5 of 32.
- Significant after Bonferroni correction: 2 of 32.
- Significant after Benjamini-Hochberg (FDR) correction: 2 of 32.
- The gap between the naive count and the corrected counts is exactly the p-hacking risk of testing many comparisons and only reporting the ones that look significant.

## Methodology & Limitations

- Two-proportion comparisons use a two-proportion z-test (pooled SE under H0). The CI column for a proportion comparison is a Wald interval for the DIFFERENCE (unpooled SE, one term per arm). Per-arm confidence intervals for a single proportion (Wilson score, which has better small-n / extreme-p coverage than Wald) are implemented separately in stats/intervals.py and exercised in the test suite, but are not the ones shown in this table.
- Mean comparisons use Welch's t-test (does not assume equal variances); confidence intervals for a mean use a t-interval with n-1 degrees of freedom.
- Normal-distribution p-values/quantiles are computed from math.erf and are accurate to double-precision (~1e-16); Student's-t values come from a continued-fraction incomplete-beta evaluation accurate to roughly 1e-10 for the sample sizes used here -- see stats/util.py for the full derivation.
- Bonferroni controls the family-wise error rate (conservative); Benjamini-Hochberg controls the false discovery rate (less conservative). Both are computed over the full family of comparisons in this run, not just the ones that happen to look interesting.
- All intervals/tests assume independent observations within each arm and a large-enough sample for the normal approximation; they do not detect or correct for novelty effects, non-independence (e.g. repeat users), or sample-ratio mismatch -- those must be checked separately.
- "Not statistically significant" is reported together with the minimum detectable effect (MDE): the smallest true effect the test had a good chance of catching given its sample size. A non-significant result with a large MDE is weak evidence either way, not evidence of no effect.
- This report does not compute observed/post-hoc power (power computed from the observed effect) -- that statistic is a monotone function of the p-value and is widely considered misleading; see stats/power.py.

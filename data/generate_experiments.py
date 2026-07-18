"""Deterministic synthetic experiment data generator.

Uses only `random.Random(seed)` from the stdlib -- no numpy. For a fixed
seed and a fixed Python version, `random.Random` produces the exact same
sequence of draws every run, which is what makes `run_demo.py`'s output
byte-identical across runs (the determinism test in tests/test_stats.py
checks this directly).

Produces:
  * a "real effect" variant vs. control (true lift baked in -- should be
    declared significant)
  * a "null" variant vs. control (identical true rate -- should NOT be
    declared significant; used to demonstrate correct non-rejection)
  * a "family" of many simultaneous comparisons (mostly null, a couple of
    real effects) at more modest sample sizes, so that naive per-comparison
    alpha=0.05 testing flags some null comparisons as "significant" purely
    by chance -- and multiple-comparison correction is needed to see that
  * a daily metric time series (for the confidence-band demo)
"""
from __future__ import annotations

import random
from typing import Dict, List, TypedDict


SEED = 20260718  # fixed seed -> fixed output, chosen to match today's demo run


class ArmData(TypedDict):
    n: int
    conversions: int


def _simulate_binomial_arm(rng: random.Random, n: int, p: float) -> ArmData:
    conversions = sum(1 for _ in range(n) if rng.random() < p)
    return {"n": n, "conversions": conversions}


def generate_two_arm_experiment(rng: random.Random, n_per_arm: int, p_control: float, p_treatment: float) -> Dict[str, ArmData]:
    control = _simulate_binomial_arm(rng, n_per_arm, p_control)
    treatment = _simulate_binomial_arm(rng, n_per_arm, p_treatment)
    return {"control": control, "treatment": treatment}


def generate_family(rng: random.Random, n_comparisons: int, n_per_arm: int, baseline_p: float, n_real_effects: int, real_effect_size: float) -> List[dict]:
    """`n_real_effects` of the comparisons have a true lift of
    `real_effect_size`; the rest are true nulls (identical rate in both
    arms). Which indices get the real effect is itself seeded/deterministic.
    """
    real_effect_indices = set(range(n_real_effects))  # first N are real effects, deterministic and simple
    family = []
    for i in range(n_comparisons):
        p_b = baseline_p + real_effect_size if i in real_effect_indices else baseline_p
        arm_a = _simulate_binomial_arm(rng, n_per_arm, baseline_p)
        arm_b = _simulate_binomial_arm(rng, n_per_arm, p_b)
        family.append(
            {
                "name": f"metric_{i + 1:02d}",
                "true_effect": p_b - baseline_p,
                "n_a": arm_a["n"],
                "x_a": arm_a["conversions"],
                "n_b": arm_b["n"],
                "x_b": arm_b["conversions"],
            }
        )
    return family


def generate_metric_series(rng: random.Random, n_days: int, base_value: float, daily_noise_sd: float, weekly_amplitude: float) -> List[float]:
    """A daily metric (e.g. conversion rate in %) with a mild weekly cycle
    plus Gaussian-ish noise (Box-Muller, stdlib `random`/`math` only).
    """
    import math

    series = []
    for day in range(n_days):
        weekly = weekly_amplitude * math.sin(2 * math.pi * day / 7.0)
        # Box-Muller transform for a standard normal draw from two uniforms.
        u1 = max(rng.random(), 1e-12)
        u2 = rng.random()
        z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
        noise = z * daily_noise_sd
        series.append(round(base_value + weekly + noise, 4))
    return series


def generate_all(seed: int = SEED) -> dict:
    rng = random.Random(seed)

    real_effect = generate_two_arm_experiment(rng, n_per_arm=4000, p_control=0.10, p_treatment=0.13)
    null_variant = generate_two_arm_experiment(rng, n_per_arm=4000, p_control=0.10, p_treatment=0.10)
    family = generate_family(
        rng,
        n_comparisons=30,
        n_per_arm=350,
        baseline_p=0.20,
        n_real_effects=3,
        real_effect_size=0.10,
    )
    metric_series = generate_metric_series(rng, n_days=42, base_value=12.0, daily_noise_sd=1.4, weekly_amplitude=0.8)

    return {
        "seed": seed,
        "real_effect": real_effect,
        "null_variant": null_variant,
        "family": family,
        "metric_series": metric_series,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(generate_all(), indent=2))

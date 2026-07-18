#!/usr/bin/env python3
"""Entry point: generates deterministic synthetic experiment data, runs the
full significance/correction/power/bands pipeline, and writes
sample_output/{significance_report.md, results.csv, run_summary.txt}.

IMPORTANT: this script only ever creates the output directory
(os.makedirs(..., exist_ok=True)) and overwrites files in place with
open(path, "w"). It never deletes the directory or its contents, so it is
safe to run repeatedly (including against a directory a user is actively
looking at) and produces byte-identical output given byte-identical inputs.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stats.run import main  # noqa: E402

if __name__ == "__main__":
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_output")
    os.makedirs(output_dir, exist_ok=True)
    main(output_dir)
    print(f"Wrote significance_report.md, results.csv, run_summary.txt to {output_dir}")

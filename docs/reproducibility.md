# Reproducible runs and benchmark snapshots

This project separates the live generated output directory from the compact baseline snapshot committed to version control.

## Environment

- Python 3.10 or newer.
- Runtime dependencies: NumPy and SciPy.
- Development dependency: pytest.
- Optional plotting dependency: Matplotlib and Pillow (for the full output suite's GIF).

Create a clean environment and run tests:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,plot]"
python -m pytest -q
```

## Rebuild all local outputs

```bash
python examples/run_full_suite.py --output-dir outputs/full-run
```

The full suite generates:
- profiles and summary JSON for 12 representative back-pressure cases;
- a 62-state back-pressure sweep and its plots;
- a 100-position shock-location curve;
- calculated critical-threshold JSON;
- representative profile, mass-flow, regime and shock-position plots;
- an 18-frame normal-shock-motion GIF;
- NASA p89, p75 and p16 comparison metrics and overlays, if the reference files download successfully;
- a run metadata JSON file and output README.

To skip network-dependent reference retrieval, add `--skip-reference-download`. This still generates the local model outputs, but the comparison metrics will not represent a fresh retrieval/comparison in that run. Do not mistake absent external comparisons for a successful benchmark.

## Reproducibility record

The numerical benchmark values are recorded in [Verification report — 2026-10-22](../reports/verification-report-2026-10-22.md). The expanded test coverage and latest successful CI runs are recorded in [Verification update — 2026-10-23](../reports/verification-report-2026-10-23.md). The baseline run was generated from source revision:

`f87b539d52ec4583b550b97baf70f5d6a9de5e69`

The full run reported Python 3.11.17, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.11.2, 301 sampled geometry stations, 12 representative cases, 62 sweep points, 100 prescribed shock positions, 18 animation frames, zero audit failures and six successfully parsed NASA distributions. Automated testing passed 65 tests on the supported Python-version matrix in the recorded CI run.

The committed files in `data/results/v0.3.0/` store the thresholds, representative summary values, comparison metrics, run metadata, complete 62-state back-pressure sweep and complete 100-position shock-location curve. They are a compact, long-lived snapshot rather than a complete replacement for every generated profile PNG or GIF. The complete full-run workflow uploads its generated directory as an Actions artifact; artifacts have a finite retention period. Re-run the script to regenerate complete plots, profiles and animation.

## How to compare a later run

1. Record the exact `git rev-parse HEAD` source revision before running.
2. Record Python, NumPy, SciPy, Matplotlib and platform versions from `run_results.json`.
3. Run the tests and full suite; preserve the exit code and audit counts.
4. Compare `critical_thresholds.json`, `representative_cases.csv`, `reference_comparison_metrics.json`, and selected profiles to the committed baseline.
5. Investigate any changed value before updating this snapshot. Distinguish intentional model changes, dependency drift, source-data drift and numerical regression.
6. Update the dated report and the release snapshot only after reviewing all differences.

## Scientific reporting rule

NASA's CDV files are analytical distributions for an idealized verification problem, not experimental measurements. Describe this evidence as verification against analytical references. Do not claim experimental validation, viscous CFD, turbulence modelling, or mesh convergence for the current analytical method-of-sections solver.

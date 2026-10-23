# Verification update — 2026-10-23

**Date:** 23 October 2026 (UTC)  
**Purpose:** record the verification expansion after the 22 October numerical baseline.  
**Solver scope:** analytical quasi-one-dimensional perfect-gas nozzle model; no finite-volume CFD and no experimental validation.

## 1. Current CI evidence

The new regression tests and full-run workflow completed successfully.

| Check | Result | Evidence |
|---|---|---|
| Test matrix | 76 passed on Python 3.10, 3.11 and 3.12 | [Tests workflow run](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/runs/39902526655) |
| Full simulation workflow | Success | [Full simulation run](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/runs/39902468449) |
| Representative operating cases | 12 | Full-run report |
| Back-pressure sweep | 62 states | Full-run report |
| Prescribed shock-position curve | 100 samples | Full-run report |
| Representative/sweep audit failures | 0 / 0 | Full-run report |
| NASA analytical reference files parsed | 6 of 6; no retrieval/parse errors | Full-run report |
| Shock-motion animation | 18 frames | Full-run report |

The full simulation action ran against commit `ddc15cb9279ac72efa7fead40c3bd716c143d766`. The three-version unit-test matrix also passed at commit `f4c6bd0a43a792f1acb36d13906be17614e49b83`. These changes expanded documentation, regression coverage and persisted results; the solver equations and full-run calculation code were not changed after the 22 October numerical baseline.

## 2. Additional checks now under automated test

- Regime classifications on both sides of the choking, shock-at-exit and shock-free design thresholds, including exact-threshold labels.
- Normal-shock jump directions: static pressure, density and temperature rise, Mach and stagnation pressure fall.
- Sensitivity of the internal shock location to default versus tighter root-position tolerances.
- Round-trip consistency between a shock position and the back-pressure ratio predicted for that position.
- Independent calculations of the three critical ratios from perfect-gas equations rather than simply asserting hard-coded values.
- Regression of the NASA p75 shock location, mass-flow rate and exit-pressure boundary condition.

These tests target regime boundaries and physical invariants where plausible-looking outputs can still hide defects. They do not by themselves prove all parameter combinations or all possible geometries.

## 3. Numerical baseline

The values in the original [22 October verification report](verification-report-2026-10-22.md) remain the numerical benchmark record. Key values are:

| Quantity | Value |
|---|---:|
| Choking-onset ratio (p_b/p_0) | 0.8805168308723905 |
| Shock-at-exit ratio (p_b/p_0) | 0.6157276425145745 |
| Shock-free supersonic design ratio (p_e/p_0) | 0.16017598173662712 |
| Choked mass flow | 0.0241192707544963 kg/s |
| Internal shock at (p_b/p_0=0.75) | 7.562286400789 in |

Reference comparisons remain against NASA's analytical CDV distributions, not experimental measurements. Reported errors and source URLs are preserved in [`reference_comparison_metrics.json`](../data/results/v0.3.0/reference_comparison_metrics.json). The committed [back-pressure sweep](../data/results/v0.3.0/back_pressure_sweep.csv) and [shock-position curve](../data/results/v0.3.0/shock_position_curve.csv) preserve the sampled data.

## 4. Reproduction commands

```bash
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/run_full_suite.py --output-dir outputs/full-run
```

Add `--skip-reference-download` to generate local results without making an external NASA request. A network-skipped run should not be cited as a fresh successful NASA comparison.

## 5. Interpretation and limitations

The evidence supports implementation-level checks and comparison against the specified analytical solution family. It does not establish experimental validation or capability for viscous, turbulent, separated, heated, real-gas, or multidimensional flows. The profile stations are sampling locations, not a finite-volume CFD mesh; no CFD grid-convergence claim is made.

The future finite-volume solver should have an independent verification record: exact/reference Sod shock-tube comparison, conservative-variable accounting, physical-admissibility and conservation checks, grid and time-step sensitivity, then a nozzle benchmark under aligned assumptions.

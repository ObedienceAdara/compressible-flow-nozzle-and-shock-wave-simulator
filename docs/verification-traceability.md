# Verification traceability matrix

This matrix maps each scientific claim to code, automated checks and persisted evidence. It describes the analytical baseline, not a CFD or experimentally validated model.

| Claim / requirement | Implementation | Automated evidence | Persisted evidence |
|---|---|---|---|
| Area–Mach relation has the correct sonic limit and branches | `src/nozzleflow/relations.py` | `tests/test_relations.py` | [model equations](model-equations.md) |
| Stagnation/static relations and ideal-gas state are self-consistent | `relations.py` | `tests/test_relations.py` | [dated verification report](../reports/verification-report-2026-10-22.md) |
| Choked mass flow agrees with the closed-form expression | `relations.py` | `tests/test_relations.py`, `tests/test_independent_regression.py` | [threshold snapshot](../data/results/v0.3.0/critical_thresholds.json) |
| Shock equations give a physical compressive jump and total-pressure loss | `relations.py`, `solver.py` | `tests/test_shock.py`, `tests/test_shock_invariants.py` | [model equations](model-equations.md) |
| Back-pressure regimes switch at calculated thresholds | `regimes.py`, `solver.py` | `tests/test_regimes.py`, `tests/test_boundary_transitions.py` | [critical-regime SVG](figures/critical-pressure-regimes.svg), [threshold JSON](../data/results/v0.3.0/critical_thresholds.json) |
| Internal shock position inverts the back-pressure relation | `shock.py`, `solver.py` | `tests/test_solver.py`, `tests/test_shock.py`, `tests/test_root_robustness.py` | [representative cases](../data/results/v0.3.0/representative_cases.csv) |
| Mass flow is consistent along computed profiles | `solution.py`, `diagnostics.py` | `tests/test_diagnostics.py`, `tests/test_shock_invariants.py` | [run manifest](../data/results/v0.3.0/run_manifest.json) |
| NASA CDV analytical distributions agree to recorded error levels | `reference_data.py`, `verification.py` | `tests/test_reference_data.py`, `tests/test_io.py` and full-run comparison | [comparison metrics](../data/results/v0.3.0/reference_comparison_metrics.json) |
| Baseline key values remain stable | Multiple modules | `tests/test_independent_regression.py` | [verification report](../reports/verification-report-2026-10-22.md) |

## Interpreting the evidence

- Equation/regime/shock tests verify specific mathematical properties in code.
- Profile audits evaluate internal consistency of computed states and boundary conditions where applicable.
- NASA comparisons evaluate the computed profile against NASA's published **analytical** distributions, with unit conversion and shock-aware interpolation.
- These checks do not establish experimental validation or reliability outside the documented ideal-gas assumptions.
- The future finite-volume solver will need its own verification traceability record, including independent Euler benchmarks, conservation evidence, physical-admissibility checks and grid/time-step sensitivity.

## Review instructions

For a review, start with [README](../README.md), inspect the [governing equations](model-equations.md), reproduce the run using [the reproducibility guide](reproducibility.md), and compare the generated outputs with the dated report and the version-controlled baseline snapshot.

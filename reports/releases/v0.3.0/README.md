# v0.3.0 baseline simulation snapshot

This directory identifies the durable scientific record for the full simulation completed on **2026-10-22 20:00:16 UTC**, using source revision:

`f87b539d52ec4583b550b97baf70f5d6a9de5e69`

The historical package metadata at that source revision reports version `0.3.0`. This snapshot is a data/report baseline, not a claim that a GitHub Release object or binary distribution has been published.

## Snapshot inventory

- [Dated verification report](../../verification-report-2026-10-22.md): setup, methods, thresholds, six analytical-reference comparisons, numerical settings, limitations and reproducibility commands.
- [Run manifest](../../../data/results/v0.3.0/run_manifest.json): exact source revision, timestamps, environment versions, sample counts and audit summary.
- [Critical thresholds](../../../data/results/v0.3.0/critical_thresholds.json): computed pressure ratios, reservoir state and choked mass flow.
- [NASA comparison metrics](../../../data/results/v0.3.0/reference_comparison_metrics.json): per-distribution RMSE, mean error, maximum absolute error, normalized RMSE, point counts and source URLs.
- [Representative cases](../../../data/results/v0.3.0/representative_cases.csv): one row per representative regime/condition, including flow rate, exit state, shock position and audit status.
- [Critical pressure regimes chart](../../../docs/figures/critical-pressure-regimes.svg).
- [Shock position chart](../../../docs/figures/shock-position-vs-back-pressure.svg).

The full generated output directory also contains per-case profile CSV/JSON/PNG files, a 62-state back-pressure sweep, a 100-position shock curve, extra diagnostic charts and an 18-frame GIF. Recreate it using the instructions in [the reproducibility guide](../../../docs/reproducibility.md); the GitHub Actions artifact is a convenience download with finite retention and is not the long-term source of record.

## Recreate

```bash
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/run_full_suite.py --output-dir outputs/full-run
```

For a network-independent generation, append `--skip-reference-download`; this will not refresh the NASA-comparison metrics.

## Scientific scope

The NASA source distributions are analytical reference solutions for an idealized inviscid case, not experimental data. This record supports verification against those analytical distributions only. It does not represent a finite-volume CFD simulation, a grid-convergence study, or experimental validation.


## Additional committed tabular outputs

- [Complete 62-state back-pressure sweep](../../../data/results/v0.3.0/back_pressure_sweep.csv).
- [Complete 100-position shock-location curve](../../../data/results/v0.3.0/shock_position_curve.csv).

Together with the representative-case table and benchmark metrics, these files preserve the key numerical outputs in version control rather than relying only on the expiring Actions artifact.


## Post-baseline verification update

The [23 October verification report](../../verification-report-2026-10-23.md) records 76 passing tests across Python 3.10, 3.11 and 3.12, the successful full simulation workflow, and the additional boundary, shock-physics, root-tolerance and independent-equation regression checks. The original numerical snapshot remains tied to the source revision recorded above.

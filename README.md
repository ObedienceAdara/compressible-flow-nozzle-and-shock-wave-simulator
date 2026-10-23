# Compressible-Flow Nozzle and Shock-Wave Simulator

[![Tests](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/workflows/tests.yml) [![Full simulation outputs](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/workflows/full-run.yml/badge.svg?branch=main)](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/workflows/full-run.yml)

**Research title:** *Quasi-One-Dimensional Compressible Flow Analysis of a Converging–Diverging Nozzle: Choking, Shock Formation and Numerical Verification*

A Python implementation of an **analytical quasi-one-dimensional, calorically perfect gas nozzle model**. Given nozzle geometry, reservoir conditions and back pressure, it classifies the ideal flow regime, constructs pressure/temperature/Mach profiles, calculates choked mass flow and locates an internal normal shock where applicable.

**Package:** `nozzleflow 0.3.1` · **License:** MIT · [Changelog](CHANGELOG.md) · [Release checklist](docs/release-checklist.md) · [Reproducibility guide](docs/reproducibility.md)

> **Scope:** This is an analytical method-of-sections solver, not a finite-volume CFD solver and not an experimentally validated engineering tool. It does not model viscous boundary layers, separation, turbulence, heat transfer, real-gas effects or multidimensional shock structure.

## Results at a glance

The recorded full run used source revision [`f87b539d52ec4583b550b97baf70f5d6a9de5e69`](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/commit/f87b539d52ec4583b550b97baf70f5d6a9de5e69) and completed on **22 October 2026**.

| Recorded result | Value |
|---|---:|
| Current CI test suite (Python 3.10–3.12) | 86 passed (release candidate) |
| Geometry sample stations | 301 |
| Representative flow cases | 12 |
| Back-pressure sweep samples | 62 |
| Prescribed shock-position samples | 100 |
| NASA analytical distributions compared | 6 |
| Representative / sweep audit failures | 0 / 0 |
| Shock location at $p_b/p_0=0.75$ | 7.5622864 in |
| Choked mass flow | 0.02411927075 kg/s |

### Critical pressure ratios

For NASA CDV geometry, $A_e/A_t=1.5$, $\gamma=1.4$:

| Threshold | Calculated $p_b/p_0$ |
|---|---:|
| Choking onset | 0.880516830872 |
| Normal shock at exit | 0.615727642515 |
| Shock-free supersonic design exit pressure | 0.160175981737 |

![Calculated nozzle back-pressure regime boundaries](docs/figures/critical-pressure-regimes.svg)

### Shock movement with back pressure

As back pressure falls through the internal-shock regime, the shock moves downstream from near the throat toward the exit.

![Normal-shock location versus back-pressure ratio](docs/figures/shock-position-vs-back-pressure.svg)

The full run generates individual PNG profile plots and an 18-frame shock-motion GIF. Run the [Full simulation outputs workflow](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/workflows/full-run.yml) and download its artifact to view the animation and complete case-level outputs. GitHub Actions artifacts have finite retention (the workflow is configured for up to 90 days); the key numerical baseline tables, vector charts and verification report are version-controlled below.

## NASA CDV analytical-reference comparison

NASA Glenn's Converging–Diverging Verification nozzle provides analytical centerline pressure and Mach distributions for $p_b/p_0=0.89$, $0.75$ and rounded $0.16$. This is a verification reference, not experimental measurement data.

| Case / quantity | RMSE | Maximum absolute error | Normalized RMSE |
|---|---:|---:|---:|
| p89 pressure | 0.00307677 Pa | 0.00787772 Pa | $4.6308 \times 10^{-7}$ |
| p89 Mach | $6.7375 \times 10^{-7}$ | $1.5513 \times 10^{-6}$ | $8.3698 \times 10^{-7}$ |
| p75 pressure | 0.382927 Pa | 2.734545 Pa | $5.7802 \times 10^{-5}$ |
| p75 Mach | $4.3470 \times 10^{-5}$ | $3.1040 \times 10^{-4}$ | $2.6971 \times 10^{-5}$ |
| p16 pressure | 0.352418 Pa | 2.516671 Pa | $5.3197 \times 10^{-5}$ |
| p16 Mach | $3.2241 \times 10^{-5}$ | $2.3020 \times 10^{-4}$ | $1.7389 \times 10^{-5}$ |

The full metrics, point counts and source URLs are in [`reference_comparison_metrics.json`](data/results/v0.3.0/reference_comparison_metrics.json). The committed [62-state back-pressure sweep](data/results/v0.3.0/back_pressure_sweep.csv) and [100-position shock curve](data/results/v0.3.0/shock_position_curve.csv) retain the full sweep tables. Thresholds, representative cases and run manifest are also stored in [`data/results/v0.3.0/`](data/results/v0.3.0/). The [22 October numerical baseline report](reports/verification-report-2026-10-22.md) documents units, interpolation, numerical settings, run environment and limitations. The [23 October verification update](reports/verification-report-2026-10-23.md) records the expanded 76-test suite and its CI runs.

**Boundary nuance:** the published p16 ratio 0.16 is rounded and lies just below the calculated design ratio 0.160175981737. The classifier therefore labels it `supersonic_underexpanded`; the in-nozzle profile remains shock-free and supersonic.

## Implemented capabilities

- Perfect-gas isentropic state relations and numerical inversion of the area–Mach equation on both branches.
- Static thermodynamic properties, ideal mass flow and choked mass flow.
- Normal-shock jump relations including downstream Mach and stagnation-pressure loss.
- NASA CDV area law with continuous off-grid evaluation for shock positioning.
- Back-pressure classification: zero-flow limit, unchoked subsonic, choking transition, internal normal shock, shock at exit and shock-free supersonic in-nozzle flow.
- Bracketed Brent root solve for internal shock position.
- Duplicate axial coordinates at a shock, preserving upstream then downstream state.
- Mass-flow, exit-pressure and shock-structure diagnostics.
- CSV/JSON exports, profile plots, parameter sweeps, shock-position curves and shock-motion animation.
- NASA `.gen` distribution parsing, unit conversion and shock-aware error metrics.
- Automated tests and GitHub Actions for Python 3.10, 3.11 and 3.12.

## Quick start

Python 3.10 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,plot]"
python -m pytest -q
```

Run the NASA p75 internal-shock case:

```bash
nozzleflow --nasa-case p75 --out-dir outputs/nasa-p75
```

Regenerate the complete study (profiles, tables, charts and animation):

```bash
python examples/run_full_suite.py --output-dir outputs/full-run
```

The full run attempts to download NASA reference distributions. To generate local outputs without network access, add `--skip-reference-download`. For baseline capture and review instructions, read the [Reproducibility guide](docs/reproducibility.md).

## Model assumptions and units

The default model uses $\gamma=1.4$ and $R=287.05\;\mathrm{J/(kg\,K)}$. Solver quantities use SI units: Pa, K, m, m², kg/m³, m/s and kg/s. NASA coordinates and pressure are converted from inches and psi.

The model assumes steady flow and locally isentropic regions separated by an ideal normal shock. Total pressure drops across the shock. External plume adjustment is outside the solver domain; exit pressure need not equal back pressure for shock-free supersonic in-nozzle states.

## Repository map

```text
src/nozzleflow/                 Relations, geometry, regimes, solver, diagnostics and I/O
tests/                          Equation, regime, shock and regression tests
examples/                       NASA case and complete-run runner
data/reference/                 Reference-source notes
data/results/v0.3.0/            Durable sweep, threshold, metric, manifest and case snapshots
CHANGELOG.md                    Versioned project changes and release scope
docs/model-equations.md         Governing equations and implementation conventions
docs/verification-plan.md       Current status and future CFD verification ladder
docs/reproducibility.md         Commands and baseline reproduction steps
docs/results-data-dictionary.md  Column definitions, units and snapshot semantics
docs/verification-traceability.md Claims mapped to tests and evidence
docs/release-checklist.md       Release gate and manual publication checklist
docs/figures/                   README-ready vector charts
reports/                        Dated verification report and release snapshot index
.github/workflows/release.yml   Tag-triggered draft release with checksums/provenance
```

## Verification versus validation

Agreement with NASA's published analytical distributions supports **verification against that analytical benchmark under aligned assumptions**. It does not establish experimental validation. This implementation does not discretize the Euler equations on a computational mesh, so finite-volume grid-convergence claims do not apply to the current method-of-sections solver.

A future numerical solver should first be tested against an exact or trusted one-dimensional Euler benchmark such as Sod's shock tube, demonstrate conservation and physical admissibility, and report grid/time-step refinement before moving to nozzle flow.

## Primary references

- [NASA Glenn CDV verification nozzle](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html)
- [NASA Glenn verification assessment guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html)
- [NASA NACA Report 1135: equations, tables and charts for compressible flow](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19930091059.pdf)

## License

Released under the MIT License. See [`LICENSE`](LICENSE).

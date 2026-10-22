# Compressible-Flow Nozzle and Shock-Wave Simulator

**Project title:** *Quasi-One-Dimensional Compressible Flow Analysis of a Converging–Diverging Nozzle: Choking, Shock Formation and Numerical Verification*

A research-oriented Python project for learning, implementing, and verifying classical compressible-flow relations in a converging–diverging (CD) nozzle. The project is being developed as an auditable engineering study: governing equations, stated assumptions, reproducible test cases, plots, and verification evidence take priority over animation or a polished interface.

> **Current scope:** This repository starts with analytical relations, a reproducible NASA CDV nozzle geometry, and unit tests. A back-pressure/shock-location model and a finite-volume CFD solver are future milestones; they must not be treated as implemented until their tests and verification studies are added.

## Research question

For a fixed nozzle geometry and reservoir condition, how does changing the downstream/back pressure affect the mass-flow rate, Mach-number distribution, and admissible flow regime—including choking, supersonic expansion, and a possible internal normal shock?

## Objectives

1. Implement isentropic compressible-flow relations for a calorically perfect ideal gas.
2. Compute the subsonic or supersonic Mach number associated with an area ratio.
3. Calculate static properties and mass flow from stagnation conditions and Mach number.
4. Implement normal-shock jump relations and check their physical constraints.
5. Reproduce the geometry and selected reference conditions of NASA's CDV verification nozzle.
6. Build a verification suite before adding a finite-volume solution method.
7. Record assumptions, numerical errors, and model limitations so the results are technically defensible.

## Model assumptions

The analytical baseline assumes steady, quasi-one-dimensional flow of a calorically perfect ideal gas. The initial air model uses \(\gamma=1.4\) and \(R=287.05\;\mathrm{J\,kg^{-1}\,K^{-1}}\) in SI units. Isentropic relations assume reversible, adiabatic flow without friction or heat transfer. A normal shock is treated as an abrupt, adiabatic jump in an otherwise perfect-gas model.

These assumptions do **not** describe all effects in a real nozzle. Boundary layers, wall friction, heat transfer, multidimensional flow, separation, turbulence, and chemical/thermodynamic non-idealities are outside the initial analytical model.

## Planned capabilities

| Capability | Status |
|---|---|
| Isentropic temperature, pressure and density ratios | Initial analytical implementation |
| Area–Mach relation and branch-specific numerical solution | Initial analytical implementation |
| Static-state and mass-flow calculations | Initial analytical implementation |
| Choked mass-flow calculation | Initial analytical implementation |
| Normal-shock jump relations | Initial analytical implementation |
| NASA CDV nozzle area profile | Initial geometry implementation |
| Automated unit tests and continuous integration | Initial test infrastructure |
| Back-pressure sweep and internal shock-location solver | Planned; not yet implemented |
| Profile plots and machine-readable result export | Planned |
| Finite-volume Euler solver and grid-refinement study | Planned extension |
| Comparison against NASA reference distributions | Verification task; must be reported with computed error metrics |

See [docs/verification-plan.md](docs/verification-plan.md) for the development sequence and evidence required before making verification claims.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

The library API is intentionally small and numerical-first. Example use:

```python
from nozzleflow.relations import (
    isentropic_ratios,
    mach_from_area_ratio,
    normal_shock,
)

area_ratio = 1.5
mach_sub = mach_from_area_ratio(area_ratio, branch="subsonic")
mach_sup = mach_from_area_ratio(area_ratio, branch="supersonic")

print("Subsonic solution:", mach_sub)
print("Supersonic solution:", mach_sup)
print("Ratios at M = 2:", isentropic_ratios(2.0))
print("Normal shock at M1 = 2:", normal_shock(2.0))
```

Use absolute SI units for dimensional inputs unless a function explicitly documents otherwise. The NASA reference case is in inches, psi, and degrees Rankine; convert units before comparing dimensional values. Dimensionless pressure ratios and Mach numbers can be compared directly.

## Reference case: NASA CDV nozzle

NASA's Converging–Diverging Verification (CDV) case describes steady, inviscid, non-heat-conducting air flow. Its documented nozzle extends from \(x=0\) to \(10\) inches, has a throat at \(x=5\) inches, and uses areas of \(2.5\), \(1.0\), and \(1.5\;\mathrm{in^2}\) at the inlet, throat, and exit. The reference case uses total pressure \(p_0=1.0\) psi, total temperature \(T_0=100\ ^\circ R\), and exit static pressures of \(0.89\), \(0.75\), and \(0.16\) psi.

NASA supplies analytic centerline pressure and Mach distributions for those conditions. The \(p_e/p_0=0.75\) distribution includes a discontinuity representing a normal shock in the diverging section. See the source and file links in [data/reference/README.md](data/reference/README.md).

**Data status:** This repository documents links to NASA's public reference files; it does not claim to contain NASA's files locally unless they are explicitly committed under `data/reference/`. The NASA CDV distributions are analytical comparison data, not experimental measurements.

## Verification strategy

Each numerical feature should be accompanied by checks appropriate to its model:

- **Equation-level tests:** special cases, valid domains, limiting behaviour, and known ratios.
- **Conservation checks:** mass flow must be consistent across stations for the stated steady quasi-one-dimensional model.
- **Shock checks:** downstream Mach must be subsonic for a normal shock with upstream Mach greater than one; pressure and density rise, while stagnation pressure falls.
- **Benchmark comparison:** compare computed values to the selected NASA CDV analytic distributions under matching geometry, units, assumptions, and boundary conditions.
- **Numerical convergence:** for a future finite-volume solver, refine the grid and report errors and convergence behaviour. A visually plausible shock is not evidence of grid independence.

Keep verification (solving the stated equations correctly) separate from validation (comparison with physical observations). See NASA's [Verification Assessment](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html) guidance.

## Repository layout

```text
.
├── README.md
├── pyproject.toml
├── src/nozzleflow/
│   ├── __init__.py
│   ├── relations.py
│   └── geometry.py
├── examples/
│   └── nasa_cdv_case.json
├── tests/
│   ├── test_relations.py
│   └── test_geometry.py
├── data/reference/README.md
├── docs/verification-plan.md
└── .github/workflows/tests.yml
```

## Primary references

1. NASA Glenn Research Center, [Converging-Diverging Verification (CDV) Nozzle](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html) — geometry, conditions, flow regimes and analytic reference distributions.
2. NASA Glenn Research Center, [Isentropic Flow Equations](https://www.grc.nasa.gov/WWW/BGH/isentrop.html) — perfect-gas isentropic relations and area–Mach relationship.
3. NASA Glenn Research Center, [Mass Flow Rate Equations](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/mass-flow-rate-equations/) — continuity, compressible mass flow and choking.
4. NASA, [Equations, Tables, and Charts for Compressible Flow (NACA Report 1135)](https://www.nasa.gov/wp-content/uploads/2023/03/equations-tables-charts-compressibleflow-report-1135.pdf) — established compressible-flow and shock relations.
5. NASA Glenn Research Center, [Tutorial on CFD Verification and Validation](https://www.grc.nasa.gov/www/wind/valid/tutorial/tutorial.html) and [Verification Assessment](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html) — verification practices and error assessment.
6. NPARC Alliance, [Verification and Validation Archive](https://www.grc.nasa.gov/www/wind/valid/archive.html) — additional cases, including Sod's shock tube, if the project later grows into a conservation-law solver.
7. Anderson, J. D., *Modern Compressible Flow: With Historical Perspective*, McGraw-Hill — recommended textbook background; consult the edition available to you.

## Reproducibility and citation

Record units, parameter values, equation sources, software versions, solver tolerances, and plot-generation commands for every reported result. Attribute third-party reference data and retain their original descriptions. Do not label synthetic calculations as experimental data or describe an unverified result as validated.

## License

No license has yet been selected for this repository. Until one is added, do not assume that third parties have permission to redistribute or reuse the project code.
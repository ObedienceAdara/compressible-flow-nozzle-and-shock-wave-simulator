# Contributing and development notes

This is an aerospace engineering learning and verification project. Changes should make the physics, numerical method, units, and limits of the model easier to audit.

## Scope of the current solver

The current package implements an analytical quasi-one-dimensional perfect-gas nozzle model with isentropic regions and an ideal normal shock. It is not a finite-volume CFD solver. It does not model viscosity, turbulence, boundary-layer separation, heat transfer, real-gas effects or multidimensional shock structure.

NASA CDV files are analytical comparison distributions, not experiments. A good match is verification evidence for aligned analytical assumptions; it must not be described as experimental validation.

## Before proposing a change

1. Identify the governing equation or documented requirement.
2. State assumptions, units, sign conventions and permitted input ranges in the function or relevant documentation.
3. Add tests for relevant physical limits, invalid inputs and at least one independently checkable case.
4. Keep analytical relations separate from any future finite-volume discretization and boundary-condition logic.
5. Do not alter source reference data silently. Preserve raw source headers and record unit conversions.
6. If benchmark outputs change, include a before/after table with units and explain why the change is physically or numerically justified.
7. Keep release metadata and `CITATION.cff` aligned when the package version changes.

## Local setup

Python 3.10 or newer is supported.

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/verify_release_snapshot.py
python examples/run_full_suite.py --output-dir outputs/full-run
```

The full run attempts to download NASA's analytical distributions. Use `--skip-reference-download` to generate local model results offline; do not claim that this offline run performs a fresh NASA comparison.

## Numerical-result checklist

- Is the result dimensionally consistent?
- Are input ranges, model assumptions and units explicit?
- Does a limiting case reproduce a known result?
- Does the calculation preserve the applicable conservation law?
- Is the solver method described accurately?
- If a reference is used, are source, units, matching conditions, excluded points and error metrics identified?
- Are discontinuities handled without smoothing across a shock?
- Are the numerical tests, benchmark output and source revision recorded?
- Are known limitations and untested cases acknowledged?

Plots and animations are useful diagnostics but do not replace equation-level tests, conservation checks, independent reference comparisons or appropriate convergence studies. Profile sampling locations in this analytical implementation are not a CFD computational mesh and must not be presented as a grid-convergence study.

## Pull requests and issues

Use the repository pull-request template and solver-defect issue form. A review should be able to reproduce the reported behavior from a command, defined inputs, and a known source revision.

Before a tagged release, follow [the release checklist](docs/release-checklist.md) and inspect [the verification traceability matrix](docs/verification-traceability.md).

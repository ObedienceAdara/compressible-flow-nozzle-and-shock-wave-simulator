# Contributing and development notes

This is an engineering-learning and verification project. Changes should make the physics, numerical method, units, and limits of the model easier to audit.

## Before proposing a change

1. Identify the governing equation and its source.
2. State the assumptions and units in the function or documentation.
3. Add tests for physical limits, invalid inputs, and at least one independently checkable case.
4. Keep analytical relations separate from future finite-volume discretization and boundary-condition logic.
5. Do not change reference data silently. Keep raw source data unchanged and explain any conversions.

## Local setup

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Numerical-result checklist

- Is the result dimensionally consistent?
- Are the input range and model assumptions explicit?
- Does a limiting case reproduce a known result?
- Does the calculation preserve the applicable conservation law?
- If a reference is used, are the dataset, units, matching conditions, and error metric identified?
- Are known limitations and untested cases acknowledged?

Plots and animations are useful diagnostics but do not replace equation-level tests, conservation checks, reference comparisons, or grid convergence.

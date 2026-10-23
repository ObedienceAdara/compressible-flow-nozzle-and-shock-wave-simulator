# NozzleFlow 0.3.1 — release candidate notes

This release candidate closes the first analytical-solver verification/documentation pass. It keeps the same analytical flow model as the 0.3.0 numerical baseline and improves how the implementation and evidence are tested, packaged and reviewed.

## Included

- Full governing-equation documentation consistent with the implemented regime solver and internal normal-shock location calculation.
- An up-to-date verification plan, scientific-claim traceability matrix and reproduction guide.
- Regression tests for threshold transitions, normal-shock thermodynamic jump direction, root-position tolerance sensitivity and independent pressure-ratio calculations.
- Regression validation for version-controlled numerical CSV/JSON records.
- CI matrix checks on Python 3.10, 3.11 and 3.12 plus wheel/sdist build and wheel-install smoke tests.
- A tag-triggered draft-release workflow that builds distribution artifacts, reruns the full numerical suite, packages outputs, and emits SHA-256 checksums and provenance.
- README-ready SVG plots, dated verification reports, an MIT license and package citation metadata.
- Version-controlled representative cases, 62-state back-pressure sweep, 100-position shock curve, critical thresholds and NASA comparison error metrics.

## Recorded analytical baseline

For the NASA CDV geometry ((A_e/A_t=1.5), (gamma=1.4)):

- Choking-onset pressure ratio: 0.8805168308723905.
- Normal-shock-at-exit pressure ratio: 0.6157276425145745.
- Shock-free supersonic design exit pressure ratio: 0.16017598173662712.
- Choked mass flow in the published reference setup: 0.0241192707545 kg/s.
- Internal shock location for (p_b/p_0=0.75): 7.5622864 in.

The numerical values above are tied to the historical benchmark record. Newer release CI regenerates and packages a fresh full run from the tagged source; its run manifest should be used to identify the exact release commit and environment.

## Important limitations

The software is an analytical quasi-one-dimensional perfect-gas method-of-sections solver. The NASA CDV distributions are analytical references, not laboratory measurements. This release does not claim finite-volume CFD, grid-convergence verification, or experimental validation.

## How to reproduce

```bash
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/verify_release_snapshot.py
python examples/run_full_suite.py --output-dir outputs/full-run
```

The tag-triggered workflow is configured to create a **draft** GitHub release after its tests pass. A v0.3.1 tag has not been pushed through the available connection, so the draft release workflow has not yet run; create/push tag `v0.3.1` after reviewing the current green CI runs, then inspect and publish the generated draft when the repository visibility and release details are ready.

# Stage A release checklist

This checklist is intended for the first public release of the analytical solver. It separates repository readiness from the manual act of publishing a GitHub Release.

## Evidence and scientific wording

- [x] Governing-equation documentation matches implemented code.
- [x] Verification plan separates the analytical solver from a future finite-volume Euler solver.
- [x] Dated numerical baseline and later verification update are recorded.
- [x] NASA pressure and Mach references are identified as analytical distributions, not experimental measurements.
- [x] Critical ratios, reference errors, representative cases, back-pressure sweep and shock-position curve are persisted under version control.
- [x] Standalone baseline validator is available: `python examples/verify_release_snapshot.py`.
- [x] Regression tests cover threshold transitions, shock physics, root sensitivity and independent equation checks.
- [x] Traceability matrix links requirements and claims to tests and persisted evidence.

## Build and release checks

- [x] Package version, runtime `__version__` and `CITATION.cff` version agree.
- [x] Project declares its license, author, supported Python versions and repository URLs.
- [x] Source-distribution manifest includes the documentation and numerical evidence needed for review.
- [x] CI builds the wheel and source distribution and installs the wheel in an isolated target.
- [x] Tag-driven release workflow runs tests on Python 3.10–3.12 and produces build assets, a full-run ZIP, SHA-256 checksums and provenance.
- [x] Release workflow creates a **draft** rather than silently publishing a release before review.

## Final maintainer actions

- [ ] Inspect the latest green test-matrix and full-simulation workflow runs at the exact release commit.
- [ ] Review the source diff since the numerical baseline and ensure the reported model values have not changed without an updated report.
- [ ] If the repository is intended for public review, change its visibility in GitHub Settings. Current project access is not altered by this workflow.
- [ ] Create and push the version tag (for example `v0.3.1`) at the reviewed commit. The release workflow only starts when a version tag is pushed.
- [ ] Inspect the generated draft release, confirm that wheel, source archive, full simulation outputs, `SHA256SUMS.txt` and `PROVENANCE.txt` are attached, and review the release notes.
- [ ] Publish the draft release after confirming repository visibility and license intent.
- [ ] After publication, install the wheel in a fresh environment and follow the README quick start as a final user-path check.

## What must not be claimed

- Do not call this a finite-volume CFD solver.
- Do not call NASA's analytical data experimental validation.
- Do not claim grid convergence for the 301 profile sampling stations.
- Do not state that external plume adjustment, viscosity, separation, turbulence or real-gas physics are modelled.
- Do not transfer verification evidence from one source revision to a different release tag without checking the exact run manifest.

## Manual reproduction

```bash
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/verify_release_snapshot.py
python examples/run_full_suite.py --output-dir outputs/full-run
```

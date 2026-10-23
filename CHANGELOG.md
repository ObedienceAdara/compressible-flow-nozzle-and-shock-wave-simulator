# Changelog

Notable project changes are recorded here. Numerical baselines are tied to the exact source revision and run manifest listed with each report.

## 0.3.1 — Stage A release candidate (2026-10-23)

### Added
- Expanded regression coverage for pressure-regime threshold transitions, normal-shock jump invariants, root-tolerance sensitivity, inverse shock-position consistency, and independently evaluated perfect-gas thresholds.
- A traceability matrix connecting scientific claims to source modules, tests, and persisted baseline evidence.
- A tag-driven GitHub release workflow that tests, builds, packages, checksums, and attaches the source distribution, wheel, and full-run simulation bundle as a draft release.
- A standalone validator for the committed numerical snapshots and a data dictionary describing their schemas, units and historical scope.
- Package metadata for project authorship, license, classifiers, topic keywords, and repository links.
- Durable machine-readable CSV/JSON benchmark results and reviewer-facing vector plots.

### Changed
- Documentation now describes implemented capabilities rather than the earlier planned solver.
- The README surfaces calculated pressure thresholds and NASA CDV analytical-comparison metrics.
- Full-run CI artifacts are retained for up to 90 days.
- Package version and citation metadata are aligned at 0.3.1.

### Verification
- CI passed 76 tests on Python 3.10, 3.11, and 3.12.
- The full-run workflow generated 12 representative cases, 62 back-pressure sweep states, 100 shock-position samples and an 18-frame animation.
- No representative-case or sweep audit failures were recorded; all six NASA analytical reference distributions downloaded and parsed without errors.

See [the 23 October verification update](reports/verification-report-2026-10-23.md) and [the historical numerical baseline report](reports/verification-report-2026-10-22.md).

### Scope reminder
This project remains an analytical quasi-one-dimensional, perfect-gas model. It is not a finite-volume CFD solver and has not been validated against experimental measurements. NASA CDV distributions are analytical verification references.

## 0.3.0 — Numerical solver baseline (2026-10-22)

The original recorded baseline introduced the end-to-end solver output suite and the first full comparison record. See [the v0.3.0 snapshot index](reports/releases/v0.3.0/README.md).

# Stage A release-candidate verification — 2026-10-23

**Package candidate:** `nozzleflow 0.3.1`  
**Validated source revision:** `0940fc329127cefc70a1c3bc92902e289910059e`  
**Scope:** release readiness for the analytical quasi-one-dimensional perfect-gas solver.  
**Important:** this report records CI evidence from the candidate revision; later repository-only documentation changes do not change its source revision. The tag-triggered release workflow is designed to rerun tests and regenerate the full output from the exact tagged source.

## 1. CI evidence

| Gate | Status | Evidence |
|---|---|---|
| Automated test matrix | **PASS — 86 tests** | [Tests workflow run 40020877926](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/runs/40020877926) |
| Python versions | **PASS — 3.10, 3.11, 3.12** | Same matrix run |
| Wheel build | **PASS** | Same run, `package-build` job |
| Source distribution build | **PASS** | Same run, `package-build` job |
| Distribution metadata | **PASS — twine check** | Same run, `package-build` job |
| Clean wheel install | **PASS** | Wheel installed with runtime dependencies in a new virtual environment |
| Packaged CLI | **PASS** | `nozzleflow --version` and NASA p75 CLI smoke test completed |
| Full simulation | **PASS** | [Full simulation run 40020877930](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/actions/runs/40020877930) |

## 2. Reproduced simulation scope

The full-run workflow used the existing runner and produced:

- 301 sampled geometry stations.
- 12 representative flow cases.
- 62 back-pressure sweep states.
- 100 prescribed shock-position samples.
- An 18-frame normal-shock motion animation.
- Six downloaded and parsed NASA analytical distributions: pressure and Mach for p89, p75 and p16.
- Zero representative-case audit failures.
- Zero back-pressure sweep audit failures.
- Zero NASA reference download or parsing errors.

The physical setup and values remain in [the 22 October numerical baseline report](../verification-report-2026-10-22.md). The expanded regression-test results are described in [the 23 October verification update](../verification-report-2026-10-23.md).

## 3. Current package and reviewer-facing controls

The release candidate includes:

- Consistent version metadata in `pyproject.toml`, `src/nozzleflow/__init__.py` and `CITATION.cff`.
- MIT license metadata and a checked-in `LICENSE`.
- A source-distribution manifest containing tests, documentation, example runners and recorded result snapshots.
- A clean-environment package-build smoke test in the default test workflow.
- A tag-triggered release workflow that reruns tests across Python 3.10–3.12, builds wheel/sdist, smoke-tests the wheel, generates current simulation outputs, packages the full-run ZIP, computes SHA-256 sums, and records release provenance.
- A standalone validator: `python examples/verify_release_snapshot.py`.
- Structured defect issue and pull-request templates.
- A traceability matrix connecting engineering claims to tests and persisted evidence.
- Reviewer documentation for model equations, units, data schemas, reproducibility and release checks.

## 4. Numerical evidence and limitations

The recorded values for choking-onset ratio, shock-at-exit ratio, design exit ratio, choked mass flow, p75 shock position and all six NASA comparison metrics are preserved in `data/results/v0.3.0/`. The directory name intentionally identifies the historical numerical snapshot, not the current package version.

The solver remains analytical quasi-one-dimensional flow. NASA CDV distributions are analytical references, not experimental measurements. This is not a finite-volume CFD solver; the profile samples do not establish mesh convergence. No claim is made for viscous, turbulent, separated, heated, real-gas or multidimensional shock-boundary-layer physics.

## 5. Remaining manual publication actions

The tooling available for this run did not expose repository-visibility or tag/release-creation controls, so these external GitHub actions have **not** been performed:

1. If the code is ready for public review, change repository visibility in GitHub Settings. It remains private until an owner changes that setting.
2. Review the current green CI runs and final diff.
3. Create and push tag `v0.3.1` at the intended final commit. The repository's `.github/workflows/release.yml` listens for `v*` tags and will create a draft release only after its gate succeeds.
4. Inspect the draft's wheel, source archive, full-run ZIP, checksums and provenance, then publish it manually.

Until the tag is pushed and the draft is published, `0.3.1` should be treated as a release candidate prepared in the repository, not a published GitHub Release or a PyPI publication.

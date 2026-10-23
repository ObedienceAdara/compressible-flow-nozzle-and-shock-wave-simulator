# Results data dictionary

This page describes the checked-in baseline snapshots under `data/results/v0.3.0/`. They preserve the values from the recorded v0.3.0 numerical run; the folder name is historical and is intentionally not renamed to the 0.3.1 release candidate.

## critical_thresholds.json

| Key | Meaning | Unit / convention |
|---|---|---|
| `baseline_source_revision` | Git commit used for the baseline run | Full commit SHA |
| `run_completed_utc` | Timestamp for the baseline run | ISO 8601 UTC |
| `gamma` | Ratio of specific heats | Dimensionless |
| `gas_constant_j_kg_k` | Specific gas constant | J/(kg K) |
| `reservoir_total_pressure_pa` | Reservoir stagnation pressure | Pa |
| `reservoir_total_temperature_k` | Reservoir stagnation temperature | K |
| `exit_area_to_throat_area` | (A_e/A_t) | Dimensionless |
| `choking_back_pressure_ratio` | Critical pressure ratio at choking onset | (p_b/p_0) |
| `shock_at_exit_back_pressure_ratio` | Critical ratio for a normal shock at the exit | (p_b/p_0) |
| `isentropic_supersonic_exit_pressure_ratio` | Design exit static-pressure ratio for the supersonic branch | (p_e/p_0) |
| `subsonic_exit_mach_at_choking` | Exit Mach at choking onset | Dimensionless |
| `supersonic_exit_mach` | Isentropic supersonic exit Mach | Dimensionless |
| `choked_mass_flow_rate_kg_s` | Calculated ideal choked mass flow | kg/s |

## representative_cases.csv

Each row contains one representative pressure condition.

| Column | Meaning | Unit / convention |
|---|---|---|
| `case_name` | Stable case identifier | Text |
| `back_pressure_ratio` | Imposed (p_b/p_0) | Dimensionless |
| `regime` | Solver's deterministic flow-regime label | Enum value |
| `mass_flow_rate_kg_s` | Computed ideal mass flow | kg/s |
| `exit_mach` | Mach at final profile station (downstream state if a shock is at exit) | Dimensionless |
| `exit_pressure_pa` | Final profile static pressure | Pa |
| `exit_pressure_over_p0` | Exit static pressure divided by upstream total pressure | Dimensionless |
| `back_pressure_pa` | Imposed downstream pressure | Pa |
| `shock_position_m`, `shock_position_in` | Internal shock coordinate, empty if no shock was returned | m / in |
| `mass_flow_relative_spread` | Maximum relative spread of (ho V A) compared with reported mass flow | Dimensionless |
| `audit_passed` | Result of the internal consistency audit | Boolean text |

For shock-free supersonic cases, the external plume is outside the model domain and the computed exit pressure need not equal back pressure. Do not treat this expected mismatch as a failed exit-pressure boundary condition.

## back_pressure_sweep.csv

Contains the full 62-state pressure sweep. Column meanings match `representative_cases.csv`, except `case_name` is absent because the ratio is the case coordinate. Rows are sorted by increasing `back_pressure_ratio`. Empty shock-position fields mean that no internal normal-shock coordinate applies to that state.

## shock_position_curve.csv

Contains 100 trial shock coordinates:

| Column | Meaning | Unit / convention |
|---|---|---|
| `shock_position_m` | Assumed normal-shock axial coordinate | m |
| `shock_position_in` | Same coordinate converted to inches | in |
| `back_pressure_ratio` | Calculated back-pressure ratio implied by the assumed shock position | (p_b/p_0) |

As the assumed shock moves downstream, the compatible back pressure decreases over the internal-shock interval. The curve endpoints are sampled slightly inside the throat and exit, so they approach but do not exactly equal the theoretical threshold locations.

## reference_comparison_metrics.json

The `comparisons` object has six metrics: pressure and Mach for each NASA case p89, p75 and p16. The keys include both quantity and case (for example, `pressure_p75`, `mach_p75`).

- `n_points`: number of reference stations included in the metric.
- `n_excluded_at_discontinuity`: number of reference points at the computed shock coordinate that were excluded.
- `rmse`: root-mean-square error in the reported quantity's units.
- `mean_error`: mean signed prediction-minus-reference error.
- `max_absolute_error`: maximum pointwise absolute error.
- `normalized_rmse`: RMSE divided by maximum absolute reference magnitude.
- `source_url`: original NASA distribution URL.

Pressure metrics use pascals; Mach metrics are dimensionless. The comparator interpolates separately upstream and downstream of a duplicated shock coordinate. These published NASA distributions are analytical references, not experimental measurements.

## run_manifest.json

Records source revision, package snapshot, run timestamp, Python/NumPy/SciPy/Matplotlib versions, sample counts, audit failure counts and the primary NASA source. The manifest is historical evidence; it should not be edited to describe a newer run. A tag-triggered release produces its own output directory and provenance metadata for the exact tagged source.

## Validation

Run the standard test suite and the dependency-light snapshot validator:

```bash
python -m pytest -q
python examples/verify_release_snapshot.py
```

The snapshot validator checks schema, row counts, critical-ratio ordering, monotonic shock-curve behaviour, selected regression values, and the six reference metric records. It does not rerun the solver or fetch NASA sources.

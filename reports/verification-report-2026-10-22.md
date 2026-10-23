# Verification report — 2026-10-22 baseline

**Project:** Compressible-Flow Nozzle and Shock-Wave Simulator  
**Source revision used for the recorded run:** [`f87b539d52ec4583b550b97baf70f5d6a9de5e69`](https://github.com/ObedienceAdara/compressible-flow-nozzle-and-shock-wave-simulator/commit/f87b539d52ec4583b550b97baf70f5d6a9de5e69)  
**Run completed:** 2026-10-22 20:00:16 UTC  
**Method:** steady analytical quasi-one-dimensional flow of a calorically perfect ideal gas. This is not a finite-volume CFD calculation.

## 1. Execution record

The GitHub Actions workflow named **Full simulation outputs** completed successfully for the recorded source revision. The recorded full run reports:

| Item | Result |
|---|---:|
| Automated tests | 65 passed; matrix coverage Python 3.10, 3.11, 3.12 in the preceding CI run |
| Geometry sample stations | 301 |
| Representative operating cases | 12 |
| Back-pressure sweep states | 62 |
| Prescribed shock-position curve samples | 100 |
| Shock animation | 18 frames |
| Representative-case audit failures | 0 |
| Back-pressure sweep audit failures | 0 |
| NASA pressure/Mach source files downloaded and parsed | 6 of 6 |
| Reference download/parse errors | 0 |

The full-run job also runs the 65-test suite on Python 3.11 before generating outputs.

## 2. Model and reference conditions

The NASA Glenn CDV analytical benchmark documents an inviscid, non-heat-conducting converging–diverging nozzle. The conditions used by the runner are:

| Parameter | Value |
|---|---:|
| Gas model | Calorically perfect air |
| Specific-heat ratio, γ | 1.4 |
| Specific gas constant, (R) | 287.05 J/(kg K) |
| Reservoir total pressure, (p_0) | 1 psi = 6894.757293168 Pa |
| Reservoir total temperature, (T_0) | 100 °R = 55.5555555556 K |
| Axial domain | 0–10 in |
| Inlet / throat / exit area | 2.5 / 1.0 / 1.5 in² |
| Exit-to-throat area ratio | 1.5 |
| NASA exit-pressure ratios compared | 0.89, 0.75, 0.16 |
| Data stations per pressure or Mach distribution | 51 |

The geometry uses the piecewise-cosine area law. Off-grid area evaluation uses the continuous area function, not just interpolation between the sampled profile points.

## 3. Critical values

| Quantity | Calculated value |
|---|---:|
| Choking-onset back pressure, (p_b/p_0) | 0.8805168308723905 |
| Back pressure for a normal shock at the exit, (p_b/p_0) | 0.6157276425145745 |
| Shock-free supersonic design exit pressure, (p_e/p_0) | 0.16017598173662712 |
| Subsonic exit Mach at choking onset | 0.4302617321181021 |
| Isentropic supersonic exit Mach | 1.8541235267373257 |
| Choked mass flow | 0.0241192707544963 kg/s |
| Shock location for (p_b/p_0=0.75) | 7.562286400789 in |

The critical ratios are dimensionless and depend on geometry and γ; the dimensional mass flow also depends on reservoir conditions and gas properties.

### Representative operating cases

| Case | (p_b/p_0) | Classified regime | ṁ (kg/s) | Exit Mach | Shock position (in) |
|---|---:|---|---:|---:|---:|
| Zero-flow limit | 1.0000000 | `no_flow` | 0 | 0.0000000 | — |
| Subsonic | 0.9800000 | `unchoked_subsonic` | 0.010453493 | 0.1701307 | — |
| NASA p89 | 0.8900000 | `unchoked_subsonic` | 0.023276687 | 0.4114357 | — |
| Choking onset | 0.8805168 | `choked_transition` | 0.024119271 | 0.4302617 | — |
| Internal shock | 0.8200000 | `internal_normal_shock` | 0.024119271 | 0.4608076 | 6.746948 |
| NASA p75 | 0.7500000 | `internal_normal_shock` | 0.024119271 | 0.5019145 | 7.562286 |
| Internal shock | 0.6800000 | `internal_normal_shock` | 0.024119271 | 0.5508849 | 8.398163 |
| Shock at exit | 0.6157276 | `normal_shock_at_exit` | 0.024119271 | 0.6048430 | 10.000000 |
| Overexpanded | 0.5000000 | `supersonic_overexpanded` | 0.024119271 | 1.8541235 | — |
| Design pressure | 0.1601760 | `supersonic_matched` | 0.024119271 | 1.8541235 | — |
| NASA rounded p16 | 0.1600000 | `supersonic_underexpanded` | 0.024119271 | 1.8541235 | — |
| Underexpanded | 0.1000000 | `supersonic_underexpanded` | 0.024119271 | 1.8541235 | — |

Mass flow is constant at the critical value through the choked regimes. The rounded NASA input (p_b/p_0=0.16) is slightly below the calculated design ratio 0.16017598, hence the deterministic underexpanded label. Its in-nozzle state remains shock-free and supersonic.

## 4. Comparison against NASA analytical distributions

The six reference files are NASA-hosted axial pressure and Mach distributions for p89, p75 and p16. The loader converts source coordinates from inches to metres and static pressure from psi to pascals, and records the original source URL. The solver profile is evaluated at reference axial stations. For a computed profile containing a normal shock, interpolation is performed on upstream and downstream segments separately; it is not smoothed across the discontinuity.

Each distribution reports 51 comparison points and zero excluded shock-coordinate points for this run. Pressure errors below are in Pa; Mach errors are dimensionless. Normalized RMSE is RMSE divided by the maximum absolute reference value for that quantity.

| Case | Quantity | RMSE | Maximum absolute error | Normalized RMSE |
|---|---|---:|---:|---:|
| p89 | Static pressure | 0.0030767676865 Pa | 0.00787772381955 Pa | 4.63080109e-7 |
| p89 | Mach | 6.73752779015e-7 | 1.55125890910e-6 | 8.36976090e-7 |
| p75 | Static pressure | 0.382927471535 Pa | 2.73454542957 Pa | 5.78019258e-5 |
| p75 | Mach | 4.34695470532e-5 | 3.10400000000e-4 | 2.69707712e-5 |
| p16 | Static pressure | 0.352418458416 Pa | 2.51667109911 Pa | 5.31966681e-5 |
| p16 | Mach | 3.22406191976e-5 | 2.30200000000e-4 | 1.73885993e-5 |

Full precision is preserved in [`reference_comparison_metrics.json`](releases/v0.3.0/reference_comparison_metrics.json). The normalized errors are small for these matched idealized cases. In particular, the p75 pressure and Mach metrics include the numerical profile versus the published analytical distribution; this is a code-verification comparison, not a comparison with measured laboratory data.

## 5. Audits and numerical settings

- Shock location uses a bracketed Brent root solve. The default positional tolerance is (10^{-12}) m; the relative tolerance is bounded by the floating-point lower limit used by SciPy.
- Profile mass conservation is assessed through the maximum relative spread of (ρVA) compared with reported mass flow.
- Boundary pressure is checked in regimes where the model defines the exit pressure from the imposed downstream condition. Shock-free supersonic internal solutions correctly permit an exit/back-pressure mismatch because the external plume is outside the domain.
- A normal shock is represented with two values at the same axial coordinate: upstream first, downstream second.
- The full-run audit reported zero failed representative states and zero failed sweep states.

The output file records Python 3.11.17, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.11.2 on Linux. See [`run_manifest.json`](releases/v0.3.0/run_manifest.json) for the frozen metadata.

## 6. Interpretation, limitations and next evidence needed

This evidence supports the correctness of the implemented analytical relations, regime logic, shock placement and benchmark comparison for the reported cases. It does **not** establish experimental validation, general CFD accuracy or reliability outside the stated assumptions.

Not modelled: viscous boundary layers, friction, flow separation, turbulence, wall heat transfer, chemical reactions/real-gas effects, external plume adjustment and multidimensional shock-boundary-layer interaction. The 301 sampled stations are profile-output stations; they are not a computational CFD mesh and cannot be used as a substitute for grid-convergence analysis of the governing flow equations.

Before calling a future numerical CFD solver verified, implement a conservative finite-volume Euler solver, test a standard shock tube against an exact/reference solution, document conservation and physical admissibility, perform grid/time-step refinement, then compare a nozzle solution under aligned conditions against this analytical solver. Experimental validation would require suitable measurement data and uncertainty analysis.

## 7. How to reproduce

From the repository root, with Python 3.10 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,plot]"
python -m pytest -q
python examples/run_full_suite.py --output-dir outputs/full-run
```

The full script needs network access if NASA reference downloading is enabled. To regenerate local cases, sweep data, charts and animation without fetching external reference files:

```bash
python examples/run_full_suite.py --output-dir outputs/full-run --skip-reference-download
```

The files checked into `reports/releases/v0.3.0/` and `data/results/v0.3.0/` are the durable benchmark snapshot. Generated PNGs/GIFs are also available as the GitHub Actions artifact for the recorded run, subject to the artifact retention policy.

## Sources

- NASA Glenn Research Center, [CDV nozzle verification case](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html).
- NASA Glenn Research Center, [verification assessment guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html).
- NASA, [NACA Report 1135](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19930091059.pdf).

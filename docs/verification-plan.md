# Verification plan and current status

**Baseline revision:** `f87b539d52ec4583b550b97baf70f5d6a9de5e69`  
**Baseline run:** 22 October 2026 (UTC)  
**Scope:** analytical quasi-one-dimensional, calorically perfect nozzle-flow solver. This file tracks checks of the implemented model separately from future verification needs of a numerical CFD solver.

## 1. Current implementation status

The following functionality is implemented in `src/nozzleflow/` and exercised by the existing test suite and the full-run script:

- [x] Isentropic perfect-gas state and area–Mach relations, including branch selection and scalar root finding.
- [x] Static properties, ideal mass flow, critical mass flow and normal-shock jump relations.
- [x] NASA CDV reference geometry with continuous off-grid area evaluation.
- [x] Back-pressure regime classification for zero-flow limit, unchoked flow, choking onset, internal shock, shock at exit, and shock-free supersonic in-nozzle states.
- [x] Bracketed internal normal-shock positioning from target back pressure.
- [x] Profile assembly preserving both sides of a shock at a duplicated coordinate.
- [x] Mass-flow, boundary-pressure and normal-shock consistency diagnostics.
- [x] CSV/JSON exports, diagnostic plots, back-pressure and shock-location sweeps, and a shock-motion animation.
- [x] NASA CDV analytical-distribution parsing and pointwise error metrics that avoid interpolation across the discontinuity.
- [x] Automated tests on Python 3.10, 3.11 and 3.12. The baseline CI run passed 65 tests; the full-output workflow also completed successfully.

See [the dated verification report](../reports/verification-report-2026-10-22.md) for the recorded conditions, metrics and limitations. Tests and recorded benchmark figures are evidence for the stated baseline revision; subsequent source edits should rerun the workflow and update the report rather than assume previous evidence applies unchanged.

## 2. Verification checklist for the analytical implementation

### A. Equation-level and limiting-case checks

- [x] Area–Mach relation returns (A/A^*=1) at (M=1).
- [x] Both subsonic and supersonic roots reproduce a requested area ratio.
- [x] Isentropic state at zero Mach recovers the stagnation state.
- [x] The mass-flow calculation at (M=1) agrees with the closed-form choked expression.
- [x] Classical normal-shock values and qualitative jump directions are checked.
- [x] Input validation rejects physically invalid pressure, temperature, gas properties, branches and shock locations.
- [ ] Extend parameter sweeps over a broader range of γ and custom gas models before making claims beyond the default air model.

### B. Geometry and regime-boundary checks

- [x] NASA CDV domain is 0–10 in, with inlet area 2.5 in², throat at 5 in and area 1.0 in², and exit area 1.5 in².
- [x] Choking onset, shock-at-exit and shock-free supersonic design pressure ratios are calculated from the selected geometry and gas model.
- [x] Representative cases cover each implemented regime.
- [x] Full-run audit recorded no failures in the 12 representative cases or 62 back-pressure sweep samples.
- [ ] Keep testing just above and below each pressure threshold as a separate regression suite (this release adds these targeted tests).

### C. Shock and conservation checks

- [x] Shock states are stored upstream-first and downstream-second at duplicate axial coordinates.
- [x] The downstream shock state is subsonic and the upstream state supersonic for the tested internal-shock case.
- [x] Stagnation pressure decreases across the shock.
- [x] The profile mass-flow spread is computed and tested.
- [ ] Continue checking shock-location residuals and sensitivity to tighter position tolerances (targeted tests are added in this release).

### D. NASA CDV analytical comparison

Baseline conditions:

- Total pressure: 1 psi = 6894.757293168 Pa.
- Total temperature: 100 °R = 55.5555555556 K.
- Gas: γ = 1.4, R = 287.05 J/(kg K).
- Area ratio: (A_e/A_t=1.5).
- NASA reference cases: (p_b/p_0=0.89), 0.75 and rounded 0.16; 51 stations per distribution.

Reference files are pressure and Mach analytical distributions hosted by NASA. The loader retains each source URL and converts axial coordinates (in to m) and pressure (psi to Pa). It skips nonnumeric header content while preserving the reference key/source metadata. Metrics compare static pressure in Pa and dimensionless Mach. When a computed profile includes a normal shock, values are interpolated separately upstream and downstream; no line is fitted through the duplicated shock station. The recorded run has no reference download/parse errors.

The 0.16 case needs care: the calculated design ratio is 0.160175981737. The published input 0.16 is rounded and marginally lower than that value, so the classifier calls it underexpanded; the computed in-nozzle profile remains shock-free and supersonic. This is a boundary-label nuance, not evidence of an interior shock.

### E. Regression and reproducibility

- [x] Full run generates per-case CSV profiles, JSON summaries, charts, CSV sweeps and a shock-motion GIF.
- [x] Benchmark metrics and thresholds are exported to JSON.
- [x] The dated report records the baseline source revision and run environment.
- [ ] Update benchmark records only after regenerating outputs from a known source revision and reviewing any deltas.

## 3. What this verification does not establish

This analytical implementation is not a finite-volume solution of the Euler equations. It has no numerical mesh-convergence study for the governing flow PDE because it does not discretize those PDEs. The 301 geometry stations are sampling locations for profile output and do not constitute a CFD grid-refinement study; the shock coordinate uses the continuous nozzle-area function and a bracketed root solve.

The NASA data used here are analytical distributions. The comparisons do not validate the code against experiments, nor do they establish fidelity for viscous, turbulent, separated, heated, real-gas or multidimensional flows.

## 4. Future numerical CFD solver verification ladder

Before any finite-volume Euler solver is described as verified:

1. Document conservative variables, fluxes, source terms, boundary conditions and time integration.
2. Test flux functions and physical-admissibility checks independently.
3. Solve a standard 1D Euler benchmark such as Sod's shock tube and compare with an exact or trusted solution.
4. Demonstrate mass, momentum and energy conservation to stated tolerances.
5. Run grid and time-step refinement (for example N, 2N and 4N cells) and report a defined error measure or convergence estimate.
6. Only then solve the quasi-1D nozzle equations including the area source term and compare under aligned assumptions against the analytical solution in this repository.
7. Record scheme, limiter, CFL number, mesh, boundaries, stopping criteria, residual behaviour and hardware/software versions.
8. Treat experimental validation as a separate effort requiring suitable measurements and uncertainty estimates.

## References

- NASA Glenn Research Center, [CDV verification nozzle](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html).
- NASA Glenn Research Center, [Verification assessment tutorial](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html).
- NASA, [NACA Report 1135](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19930091059.pdf).

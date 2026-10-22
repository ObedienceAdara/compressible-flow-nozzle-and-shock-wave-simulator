# Verification plan

This plan separates checking the analytical relations from verifying a future nozzle solver. It is a working checklist, not a claim that every benchmark has already been run.

## 1. Scope of the present implementation

The current package implements perfect-gas analytical relations and the NASA CDV reference area law. It does not yet solve the nozzle flow field from a back-pressure boundary condition, locate an internal shock, or integrate the Euler equations using a finite-volume method. Those features need their own design, tests, and verification records.

## 2. Verification ladder

### A. Equation-level tests

The unit tests should cover:

- The area–Mach relation returns A/A* = 1 at M = 1.
- For any A/A* > 1, both subsonic and supersonic roots reproduce the requested area ratio.
- Isentropic ratios are positive and decrease with Mach for static-to-stagnation pressure and temperature.
- The static-state calculation is consistent with the ideal-gas equation of state.
- Mass flow evaluated at M = 1 and a critical area matches the closed-form choked mass-flow expression.
- The normal-shock relations return a subsonic downstream Mach number for M1 > 1, pressure and density increases, a temperature increase, and a drop in stagnation pressure.
- Invalid values and unsupported branches fail loudly rather than returning plausible-looking values.

### B. Geometry checks

For the NASA CDV nozzle area law, check the published stations:

| Axial coordinate x | Expected area |
|---:|---:|
| 0 in | 2.5 in² |
| 5 in (throat) | 1.0 in² |
| 10 in | 1.5 in² |

Sample the profile densely and confirm that the minimum area is at the throat. The source geometry is defined only for 0 <= x <= 10 in.

### C. NASA CDV analytical reference case

Use the public analytic distributions listed in [data/reference/README.md](../data/reference/README.md). The source describes steady, inviscid, non-heat-conducting air flow, with total pressure 1.0 psi and total temperature 100 deg R. It lists three exit-pressure ratios:

- 0.89: subsonic, isentropic flow.
- 0.75: supersonic flow with a normal shock in the diverging section.
- 0.16: supersonic, isentropic flow.

Before comparing outputs, align the geometry, reservoir conditions, outlet/back-pressure definition, gas model, axial stations, and units. NASA's files contain analytic comparison distributions; do not describe them as experimental validation data. The internal-shock case contains two very closely spaced axial entries at the discontinuity. Preserve both sides of the jump and never smooth or interpolate across the shock when reporting local errors.

For each matched distribution, report at least:
- number of compared stations and any excluded points, with reasons;
- maximum absolute error and root-mean-square error for Mach number;
- the same metrics for pressure ratio (or convert both solutions to a common pressure unit);
- the exact equations, solver settings, and source revision used.

The comparison is not complete until a nozzle profile solver has been implemented and these metrics have actually been computed.

### D. Future finite-volume solver

Do not start with the full CDV case as the only test. First solve a standard one-dimensional Euler benchmark such as Sod's shock tube, then progress to nozzle flow.

Minimum requirements:
1. Write the conservative Euler equations and clearly document the state vector and flux.
2. Test numerical fluxes and time-step restrictions independently.
3. Demonstrate conservation/residual behaviour and check density and pressure remain physically admissible.
4. Refine the grid (for example, N, 2N and 4N control volumes) and report a consistent error metric or grid-convergence analysis.
5. Compare against an exact or trusted reference solution under the same initial/boundary conditions.
6. Record the scheme, limiter, CFL number, mesh, boundary conditions and stopping criteria.

### E. Verification versus validation

- **Verification:** did the code solve the stated mathematical model correctly? Use analytic solutions, manufactured solutions, conservation checks, unit tests and numerical convergence.
- **Validation:** does the chosen mathematical model represent real physical behaviour adequately? Requires suitable experimental observations and awareness of their uncertainty.

A successful analytical match is valuable verification evidence, but it does not establish experimental accuracy.

## 3. Release checklist

Before describing a milestone as verified, ensure:
- [ ] Automated tests pass in a clean environment.
- [ ] Inputs and units are documented.
- [ ] Reference data source and any conversions are recorded.
- [ ] Numerical tolerances are justified and reported.
- [ ] Conservation and limiting-case checks pass.
- [ ] Comparison plots display reference and computed data with units and legends.
- [ ] Error metrics are calculated from the data, not estimated visually.
- [ ] Known limitations and untested cases are stated.

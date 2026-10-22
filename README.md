# Compressible-Flow Nozzle and Shock-Wave Simulator

**Research title:** Quasi-One-Dimensional Compressible Flow Analysis of a Converging–Diverging Nozzle: Choking, Shock Formation and Numerical Verification

A Python implementation of ideal quasi-one-dimensional nozzle-flow relations for an aerospace engineering study. The solver computes axial flow profiles from reservoir conditions, a defined converging–diverging geometry, and a prescribed back pressure. It identifies the ideal flow regime, solves for an internal normal-shock location where applicable, and exports numerical results and diagnostics.

**Important scope note:** This is an analytical method-of-sections solver. It is not yet a finite-volume CFD implementation and does not model viscous boundary layers, separation, turbulence, heat transfer, or multi-dimensional shock structure.

## Research question

For a fixed nozzle geometry and reservoir condition, how does downstream/back pressure change the mass-flow rate, Mach-number profile, static pressure and temperature, and the location of a normal shock?

## Implemented features

- Perfect-gas isentropic temperature, pressure and density ratios.
- Numerical inversion of the area–Mach relation on the subsonic and supersonic branches.
- Inversion of static-to-stagnation pressure ratio to Mach number.
- Static thermodynamic state, ideal mass-flow rate, and choked mass flow.
- Normal-shock jump ratios, including downstream Mach and stagnation-pressure loss.
- NASA CDV nozzle area law with continuous off-grid evaluation for shock positioning.
- Back-pressure regime classification: zero flow, unchoked subsonic, choking transition, internal normal shock, normal shock at exit, and shock-free overexpanded/matched/underexpanded flow.
- Bracketed root solve for internal normal-shock position.
- Piecewise profile output with two entries at the same shock coordinate (upstream followed by downstream) to preserve the discontinuity.
- Mass-flow and shock-jump diagnostics.
- CSV profile and JSON summary export; optional plot generation.
- NASA .gen reference parser and shock-aware error metrics.
- Automated unit tests and GitHub Actions across supported Python versions.

## Quick start

Python 3.10 or newer is required. Install the package and test dependencies:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev,plot]"
    pytest -q

Run the NASA p75 internal-shock benchmark:

    nozzleflow --nasa-case p75 --out-dir outputs/nasa-p75

This writes profile.csv, summary.json, and profiles.png under the output directory. To skip plotting:

    nozzleflow --nasa-case p75 --out-dir outputs/nasa-p75 --no-plot

Run the NASA p89, p75, and p16 cases in sequence:

    python examples/run_nasa_cdv_cases.py

To download the official analytical pressure and Mach distributions, cache the raw files, and compute error metrics against a selected case:

    nozzleflow --nasa-case p75 --compare-nasa --out-dir outputs/compare-p75

The reference comparison needs network access to NASA's published URLs. The solver works offline when reference comparison is not requested. Data are cached in the output folder unless a different cache path is provided.

## Model assumptions and units

The default gas model is a calorically perfect ideal gas with gamma = 1.4 and R = 287.05 J/(kg K). Dimensional solver inputs and outputs use SI units: pressure in Pa, temperature in K, axial coordinate in m, area in m², density in kg/m³, velocity in m/s and mass flow in kg/s.

The NASA reference case is documented in English engineering units: inches, square inches, psi and degrees Rankine. The dataset reader explicitly converts axial coordinates and pressure to SI units. Mach number is dimensionless.

The baseline assumes steady flow, constant total temperature, and isentropic flow on each side of an ideal normal shock. Total pressure is constant in each isentropic region and drops across the shock. This excludes frictional pressure loss, heat transfer, boundary-layer effects, flow separation and real-gas effects.

## Regime thresholds

For a nozzle with exit area Ae greater than throat area At, three dimensionless pressure ratios are calculated:

1. **Choking onset:** the back pressure for which the throat is sonic and the exit still lies on the subsonic branch.
2. **Shock at exit:** the pressure immediately downstream of a normal shock placed at the exit, calculated from the supersonic exit state and normal-shock relations.
3. **Shock-free supersonic exit pressure:** the isentropic exit pressure for the supersonic area–Mach branch.

These thresholds distinguish internal-shock flow from shock-free supersonic flow. In shock-free overexpanded or underexpanded cases, the external plume adjustment is outside the computational domain; therefore the calculated exit pressure is not necessarily equal to back pressure.

For NASA's Ae/At = 1.5 geometry and gamma = 1.4, the calculated ratios are approximately 0.88052 (choking onset), 0.61573 (shock at exit), and 0.16018 (shock-free supersonic exit).

NASA lists p_exit/p_total = 0.89, 0.75, and 0.16 as its three reference cases. The 0.16 value is rounded and slightly below the calculated 0.16018 design ratio. Consequently, the regime classifier can label it underexpanded even though the in-nozzle distribution remains shock-free and supersonic, consistent with NASA's analytical reference profile. This is intentional: the classifier uses the numerical threshold and does not silently widen a threshold to match a rounded label.

## NASA CDV reference benchmark

NASA's Converging–Diverging Verification nozzle case documents an inviscid, non-heat-conducting reference problem, its piecewise-cosine geometry, reservoir conditions, and analytic centerline distributions.

- [NASA CDV nozzle case](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html)
- [NASA perfect-gas mass flow and choking](https://www.grc.nasa.gov/www/k-12/BGP/mflchk.html)
- [NASA NACA Report 1135 — equations, tables and charts for compressible flow](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19930091059.pdf)
- [NASA CFD verification assessment guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html)

The published .gen files are analytical comparison distributions, not experimental measurements. The data loader can fetch the six pressure/Mach files for the p89, p75 and p16 cases on demand. It stores the source URL and converts data to SI units. For the p75 case, NASA's Mach file includes adjacent streamwise stations bracketing the shock at about 7.56228 inches. The solver's predicted shock position should agree with this location to the precision supported by the published data and root tolerance.

## Verification strategy

The repository includes equation-level tests and end-to-end regression tests. The solver's audit checks finite profiles, positive static quantities, mass conservation, pressure matching where the boundary condition determines exit pressure, and the expected Mach/stagnation-pressure changes across a normal shock.

For analytical benchmark comparisons, compare pressure and Mach distributions under matching geometry, total conditions, and pressure ratios. The comparison module avoids interpolation across duplicated shock coordinates. Report RMSE, mean error and maximum absolute error separately for each physical quantity. Do not label analytical comparison as experimental validation.

A future finite-volume solver should be verified separately with a known Euler benchmark such as Sod's shock tube, conservation checks, physical-admissibility checks, and grid refinement before being compared against the CDV nozzle.

## Repository structure

    src/nozzleflow/       Analytical relations, geometry, solver, diagnostics, I/O and plotting
    tests/                Unit, regime, shock-location and integration tests
    examples/             NASA CDV configuration and repeatable runners
    data/reference/       Reference sources and dataset notes
    docs/                 Model equations, algorithm and verification plan

## License

No license has been selected yet. Unless one is added, do not assume third-party permission to redistribute or reuse the code.

## Full output bundle

Run every representative back-pressure case, sweep the flow regimes, generate PNG charts and a normal-shock motion GIF, and export CSV/JSON results:

    python -m pip install -e ".[dev,plot]"
    python examples/run_full_suite.py --output-dir outputs/full-run

The script attempts to download NASA's published analytical distributions and calculates error metrics if the source files are reachable. Use `--skip-reference-download` to produce a fully offline run. The GitHub Actions workflow named **Full simulation outputs** runs the tests and generates a downloadable artifact containing the outputs.

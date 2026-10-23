# Governing equations and numerical conventions

**Implementation status:** these equations are implemented in the analytical quasi-one-dimensional solver in `src/nozzleflow/`. The code classifies back-pressure regimes, solves the internal normal-shock position, constructs the axial state profile and audits physical/numerical invariants. It is not a finite-volume CFD solver.

## 1. Model scope and symbols

The baseline is steady, adiabatic, quasi-one-dimensional flow of a calorically perfect ideal gas. The default model uses air with `gamma = 1.4` and `R = 287.05 J/(kg K)`. Reservoir total pressure and temperature are denoted by (p_0,T_0); static pressure, temperature, density and velocity by (p,T,\rho,V); Mach number by (M); and cross-sectional area by (A).

Dimensional inputs and outputs use SI units unless an external source explicitly states otherwise. The NASA CDV source uses inches, square inches, psi and degrees Rankine; the reference loader converts coordinates and pressure to SI before comparison.

The assumptions exclude distributed friction, boundary-layer displacement, separation, turbulence, heat addition, wall heat transfer, real-gas effects and multidimensional shock structure. Total pressure is constant in each isentropic region and decreases across a normal shock; total temperature is conserved across the ideal adiabatic shock.

## 2. Isentropic perfect-gas relations

For a calorically perfect gas in a locally isentropic region,

\[
\frac{T}{T_0}=\left(1+\frac{\gamma-1}{2}M^2\right)^{-1},
\qquad
\frac{p}{p_0}=\left(\frac{T}{T_0}\right)^{\gamma/(\gamma-1)},
\qquad
\frac{\rho}{\rho_0}=\left(\frac{T}{T_0}\right)^{1/(\gamma-1)}.
\]

The speed of sound and velocity are (a=\sqrt{\gamma RT}) and (V=Ma). The implementation derives density from the ideal-gas equation (\rho=p/(RT)).

## 3. Area–Mach relation

The quasi-one-dimensional isentropic area relation is

\[
\frac{A}{A^*}=\frac{1}{M}
\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{\frac{\gamma+1}{2(\gamma-1)}}.
\]

For (A/A^*>1), the relation has subsonic and supersonic roots. The solver uses bracketed scalar root finding and requires the caller to select a branch. At (A/A^*=1), the sonic state (M=1) is returned. The NASA CDV geometry is the published piecewise-cosine area law with continuous off-grid evaluation for shock positioning.

## 4. Mass flow and choking

Steady continuity is

\[
\dot m=\rho VA.
\]

For fixed (A,p_0,T_0,\gamma,R), the ideal mass flow reaches its maximum at (M=1):

\[
\dot m^*=A^*\frac{p_0}{\sqrt{T_0}}\sqrt{\frac{\gamma}{R}}
\left(\frac{2}{\gamma+1}\right)^{\frac{\gamma+1}{2(\gamma-1)}}.
\]

The solver uses this critical relation for choked regimes and verifies the profile with the relative spread of (\rho VA). Zero-flow is represented as a limiting state at (p_b=p_0); it is not a finite-speed solution.

## 5. Normal shock

For an ideal normal shock with upstream Mach (M_1>1),

\[
M_2^2=\frac{1+\frac{\gamma-1}{2}M_1^2}{\gamma M_1^2-\frac{\gamma-1}{2}},
\qquad
\frac{p_2}{p_1}=1+\frac{2\gamma}{\gamma+1}(M_1^2-1),
\]

\[
\frac{\rho_2}{\rho_1}=\frac{(\gamma+1)M_1^2}{(\gamma-1)M_1^2+2},
\qquad
\frac{T_2}{T_1}=\frac{p_2/p_1}{\rho_2/\rho_1}.
\]

The package also calculates the total-pressure ratio (p_{02}/p_{01}). A physical compressive shock must have (p_2>p_1), (\rho_2>\rho_1), (T_2>T_1), (M_2<1), and (p_{02}<p_{01}).

## 6. Back-pressure regimes and shock location

Let (p_b) be the imposed back pressure and (p_0) the upstream reservoir total pressure. The regime thresholds are expressed as dimensionless ratios (p_b/p_0):

1. **Choking onset:** the throat is sonic and the exit is on the subsonic branch.
2. **Normal shock at exit:** the isentropic supersonic exit state is followed by a normal-shock jump at the exit.
3. **Shock-free design exit:** the isentropic supersonic exit static pressure equals the selected back pressure.

For the NASA CDV case with (A_e/A_t=1.5) and \(\gamma=1.4\), the current computed values are 0.880516830872 for choking onset, 0.615727642515 for a shock at the exit, and 0.160175981737 for the shock-free supersonic design pressure.

For a target ratio between choking onset and shock-at-exit thresholds, the code evaluates the continuous geometry at a trial shock coordinate, calculates the upstream supersonic state, applies the normal-shock relations, and computes the downstream subsonic branch using the reduced downstream total pressure. A bracketed Brent root solve finds the axial coordinate that matches the target back-pressure ratio. The result stores the shock as two entries at the same coordinate (upstream state first, downstream state second); comparisons must not interpolate across this discontinuity.

Shock-free overexpanded and underexpanded cases describe only the in-nozzle state. External plume expansion/compression is outside this one-dimensional domain, so the exit static pressure need not match (p_b) in those cases.

## 7. Verification and comparison conventions

The implemented diagnostics check finite profiles, positive thermodynamic quantities, mass-flow consistency, exit-pressure matching where imposed by the regime and normal-shock structure. NASA reference comparisons align SI units and compare profile values at the source stations. For a profile containing a duplicated shock coordinate, interpolation is performed separately on each side; no smooth interpolation is made across the jump. Error metrics include point count, RMSE, mean error, maximum absolute error, normalized RMSE, and source URL.

The NASA CDV files are published analytical distributions for a verification case, not laboratory measurements. Agreement supports verification of this implementation against that analytical benchmark; it does not establish experimental validation or general CFD fidelity.

## 8. Implemented modules

- `relations.py`: perfect-gas isentropic, area–Mach, mass-flow, static-state and normal-shock relations.
- `geometry.py`: NASA CDV nozzle geometry with continuous off-grid area evaluation.
- `regimes.py`: calculated thresholds and deterministic pressure-regime classification.
- `shock.py`: back pressure for an imposed shock position and bracketed inverse shock-location calculation.
- `solver.py`: profile assembly for flow regimes and internal/exit shocks.
- `diagnostics.py`: machine-readable physical consistency audits.
- `reference_data.py` and `verification.py`: source distribution loading and quantitative comparison.
- `io.py` and `plotting.py`: CSV/JSON outputs and diagnostic figures.

## References

- NASA Glenn Research Center, [Converging–Diverging Verification Nozzle](https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html).
- NASA Glenn Research Center, [Verification Assessment Guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html).
- NASA, [NACA Report 1135: Equations, Tables, and Charts for Compressible Flow](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19930091059.pdf).

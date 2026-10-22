# Governing equations and conventions

This note records the analytical baseline and its conventions. The equations assume a calorically perfect ideal gas with constant specific-heat ratio gamma.

## 1. Definitions and symbols

- M: local Mach number.
- gamma: ratio of specific heats, cp/cv.
- R: specific gas constant.
- p0, T0: stagnation pressure and temperature for an isentropic local state.
- p, T, rho, V: static pressure, static temperature, density and speed.
- A: local duct cross-sectional area; A*: critical area associated with M = 1.
- mdot: mass-flow rate.

Dimensional code inputs use SI units. The NASA CDV reference files use inches, square inches, psi and degrees Rankine.

## 2. Isentropic ratios

For a perfect gas in an isentropic region:

```text
T/T0 = 1 / (1 + (gamma - 1) M^2 / 2)
p/p0 = (T/T0)^(gamma / (gamma - 1))
rho/rho0 = (T/T0)^(1 / (gamma - 1))
```

The local speed of sound is a = sqrt(gamma R T), and V = M a. Density then follows from rho = p/(R T).

## 3. Area–Mach relation

```text
A/A* = (1/M) *
       [ 2/(gamma + 1) * (1 + (gamma - 1) M^2/2) ]
       ^ ((gamma + 1)/(2 (gamma - 1)))
```

For A/A* > 1, there are two mathematical branches: a subsonic solution and a supersonic solution. The implementation must require the caller to choose a branch instead of silently returning one.

## 4. Mass flow and choking

Steady continuity gives mdot = rho V A. In the ideal isentropic model, the mass flow at fixed A, p0 and T0 reaches its maximum at M = 1. The critical mass-flow expression used by the package is:

```text
mdot* = A* p0 sqrt(gamma/R) / sqrt(T0)
        * (2/(gamma + 1))^((gamma + 1)/(2 (gamma - 1)))
```

The code does not infer a complete nozzle flow regime from back pressure yet. Choked mass flow is a local/critical relation, not a standalone back-pressure classifier.

## 5. Normal shock

For an ideal normal shock with upstream Mach M1 > 1:

```text
M2^2 = [1 + (gamma - 1) M1^2/2]
       / [gamma M1^2 - (gamma - 1)/2]

p2/p1 = 1 + 2 gamma/(gamma + 1) (M1^2 - 1)
rho2/rho1 = (gamma + 1) M1^2 / [(gamma - 1) M1^2 + 2]
T2/T1 = (p2/p1) / (rho2/rho1)
```

A physical compressive normal shock has p2 > p1, rho2 > rho1, T2 > T1, M2 < 1, and a lower downstream stagnation pressure. Total temperature is conserved for this ideal adiabatic shock model, while total pressure is not.

## 6. Limitations

These equations do not account for viscous boundary layers, frictional losses distributed along a duct, heat addition, wall heat transfer, separation, turbulence models, or multidimensional shock-boundary-layer interaction. Fanno and Rayleigh flow are different idealised models; they should not be mixed into this baseline without explicit model selection.

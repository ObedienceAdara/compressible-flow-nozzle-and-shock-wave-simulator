"""Quasi-one-dimensional ideal-nozzle flow solver.

The implementation is an analytical method-of-sections model. It computes
isentropic states upstream/downstream of a normal shock and does not yet solve
the Euler equations numerically.
"""
from __future__ import annotations

import math
import numpy as np
from numpy.typing import NDArray

from .geometry import NozzleGeometry
from .models import GasModel, ReservoirState
from .regimes import FlowRegime, RegimeThresholds, classify_regime, compute_regime_thresholds
from .relations import (
    area_mach_relation, choked_mass_flow_rate, isentropic_ratios,
    mach_from_area_ratio, mach_from_pressure_ratio, mass_flow_rate, normal_shock,
    static_properties,
)
from .solution import NozzleSolution
from .shock import locate_normal_shock


def _flow_states(
    mach: NDArray[np.float64],
    total_pressure_pa: NDArray[np.float64],
    total_temperature_k: float,
    gas: GasModel,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Evaluate perfect-gas properties station by station."""
    pressures = np.empty_like(mach)
    temperatures = np.empty_like(mach)
    densities = np.empty_like(mach)
    velocities = np.empty_like(mach)
    for i, (m, p0) in enumerate(zip(mach, total_pressure_pa, strict=True)):
        state = static_properties(
            float(p0), total_temperature_k, float(m), gas.gamma, gas.gas_constant
        )
        pressures[i] = state["pressure_pa"]
        temperatures[i] = state["temperature_k"]
        densities[i] = state["density_kg_m3"]
        velocities[i] = state["velocity_m_s"]
    return pressures, temperatures, densities, velocities


def _assemble_solution(
    *,
    x_m: NDArray[np.float64],
    area_m2: NDArray[np.float64],
    mach: NDArray[np.float64],
    total_pressure_pa: NDArray[np.float64],
    reservoir: ReservoirState,
    back_pressure_pa: float,
    gas: GasModel,
    regime: FlowRegime,
    thresholds: RegimeThresholds,
    mass_flow_kg_s: float,
    shock_position_m: float | None = None,
    notes: tuple[str, ...] = (),
) -> NozzleSolution:
    """Construct an immutable solution with all thermodynamic states."""
    pressure, temperature, density, velocity = _flow_states(
        mach, total_pressure_pa, reservoir.total_temperature_k, gas
    )
    return NozzleSolution(
        x_m=x_m, area_m2=area_m2, mach=mach,
        pressure_pa=pressure, temperature_k=temperature,
        density_kg_m3=density, velocity_m_s=velocity,
        stagnation_pressure_pa=total_pressure_pa,
        mass_flow_rate_kg_s=mass_flow_kg_s,
        back_pressure_pa=back_pressure_pa, regime=regime,
        thresholds=thresholds, shock_position_m=shock_position_m, notes=notes,
    )


def _piecewise_choked_mach(
    geometry: NozzleGeometry,
    gas: GasModel,
    downstream_branch: str = "supersonic",
) -> NDArray[np.float64]:
    """Return choked profile with subsonic inlet and selected post-throat branch."""
    at = geometry.throat_area_m2
    throat = geometry.throat_index
    result = np.empty_like(geometry.x_m)
    for i, area in enumerate(geometry.area_m2):
        ratio = float(area / at)
        if i < throat:
            branch = "subsonic"
        elif i == throat:
            result[i] = 1.0
            continue
        else:
            branch = downstream_branch
        result[i] = mach_from_area_ratio(ratio, branch, gas.gamma)
    return result



def _shock_solution(
    geometry: NozzleGeometry,
    reservoir: ReservoirState,
    back_pressure_pa: float,
    gas: GasModel,
    regime: FlowRegime,
    thresholds: RegimeThresholds,
    shock_x_m: float,
) -> NozzleSolution:
    """Build separate upstream/downstream states around a normal-shock jump."""
    x_base=geometry.x_m
    area_base=geometry.area_m2
    xs=float(shock_x_m)
    area_s=geometry.area_at(xs)
    area_ratio=area_s/geometry.throat_area_m2
    m1=mach_from_area_ratio(area_ratio,"supersonic",gas.gamma)
    jump=normal_shock(m1,gas.gamma)
    m2=jump["downstream_mach"]
    p0_up=reservoir.total_pressure_pa
    p0_down=p0_up*jump["stagnation_pressure_ratio"]
    a_star_down=area_s/area_mach_relation(m2,gas.gamma)

    before=np.flatnonzero(x_base < xs)
    after=np.flatnonzero(x_base > xs)
    x_before=x_base[before]
    area_before=area_base[before]
    mach_before=np.empty_like(x_before)
    for i,(xi,ai) in enumerate(zip(x_before,area_before,strict=True)):
        branch="subsonic" if xi < geometry.throat_x_m else "supersonic"
        mach_before[i]=mach_from_area_ratio(float(ai/geometry.throat_area_m2),branch,gas.gamma)

    x_after=x_base[after]
    area_after=area_base[after]
    mach_after=np.array([
        mach_from_area_ratio(float(ai/a_star_down),"subsonic",gas.gamma)
        for ai in area_after
    ],dtype=float)

    x=np.concatenate([x_before,[xs,xs],x_after])
    area=np.concatenate([area_before,[area_s,area_s],area_after])
    mach=np.concatenate([mach_before,[m1,m2],mach_after])
    p0_profile=np.concatenate([
        np.full(x_before.shape,p0_up),
        np.array([p0_up,p0_down]),
        np.full(x_after.shape,p0_down),
    ])
    mdot=choked_mass_flow_rate(
        geometry.throat_area_m2,p0_up,reservoir.total_temperature_k,
        gas.gamma,gas.gas_constant,
    )
    p1=static_properties(p0_up,reservoir.total_temperature_k,m1,gas.gamma,gas.gas_constant)
    p2=static_properties(p0_down,reservoir.total_temperature_k,m2,gas.gamma,gas.gas_constant)
    jump_pressure_error=(p2["pressure_pa"]/(p1["pressure_pa"]*jump["pressure_ratio"]))-1.0
    return _assemble_solution(
        x_m=x,area_m2=area,mach=mach,total_pressure_pa=p0_profile,
        reservoir=reservoir,back_pressure_pa=back_pressure_pa,gas=gas,regime=regime,
        thresholds=thresholds,mass_flow_kg_s=mdot,shock_position_m=xs,
        notes=(
            "Normal shock is represented by duplicate axial coordinates (upstream then downstream state).",
            f"Shock pressure-jump relative consistency error: {jump_pressure_error:.3e}.",
        ),
    )


def solve_nozzle(
    geometry: NozzleGeometry,
    reservoir: ReservoirState,
    back_pressure_pa: float,
    gas: GasModel = GasModel(),
    boundary_tolerance: float = 1e-8,
) -> NozzleSolution:
    """Solve steady ideal quasi-1D flow for geometry and specified back pressure.

    Supports no-flow, unchoked-subsonic, choked-transition and shock-free
    supersonic-in-nozzle cases. The internal-shock regime is implemented in
    the following solver increment.
    """
    pb = float(back_pressure_pa)
    if not math.isfinite(pb) or pb <= 0.0:
        raise ValueError("back_pressure_pa must be positive and finite.")
    if geometry.area_m2[-1] <= geometry.throat_area_m2:
        raise ValueError("Exit area must exceed throat area for a CD nozzle.")
    thresholds = compute_regime_thresholds(geometry, gas)
    regime = classify_regime(pb, reservoir, thresholds, boundary_tolerance)
    x = geometry.x_m
    area = geometry.area_m2
    p0 = reservoir.total_pressure_pa
    t0 = reservoir.total_temperature_k
    p0_profile = np.full_like(x, p0)

    if regime == FlowRegime.NO_FLOW:
        mach = np.zeros_like(x)
        return _assemble_solution(
            x_m=x, area_m2=area, mach=mach, total_pressure_pa=p0_profile,
            reservoir=reservoir, back_pressure_pa=pb, gas=gas, regime=regime,
            thresholds=thresholds, mass_flow_kg_s=0.0,
            notes=("Zero-through-flow limit: back pressure equals reservoir total pressure.",),
        )

    if regime == FlowRegime.UNCHOKED_SUBSONIC:
        exit_pressure_ratio = pb / p0
        exit_mach = mach_from_pressure_ratio(exit_pressure_ratio, gas.gamma)
        if exit_mach <= 0.0:
            raise RuntimeError("Positive discharge requires a positive exit Mach number.")
        effective_critical_area = geometry.exit_area_m2 / area_mach_relation(exit_mach, gas.gamma)
        mach = np.array([
            mach_from_area_ratio(float(a / effective_critical_area), "subsonic", gas.gamma)
            for a in area
        ])
        mdot = mass_flow_rate(
            geometry.exit_area_m2, p0, t0, exit_mach, gas.gamma, gas.gas_constant
        )
        return _assemble_solution(
            x_m=x, area_m2=area, mach=mach, total_pressure_pa=p0_profile,
            reservoir=reservoir, back_pressure_pa=pb, gas=gas, regime=regime,
            thresholds=thresholds, mass_flow_kg_s=mdot,
            notes=("Unchoked isentropic flow; effective critical area is below the geometric throat area.",),
        )

    if regime == FlowRegime.CHOKED_TRANSITION:
        mach = _piecewise_choked_mach(geometry, gas, downstream_branch="subsonic")
        mdot = choked_mass_flow_rate(
            geometry.throat_area_m2, p0, t0, gas.gamma, gas.gas_constant
        )
        return _assemble_solution(
            x_m=x, area_m2=area, mach=mach, total_pressure_pa=p0_profile,
            reservoir=reservoir, back_pressure_pa=pb, gas=gas, regime=regime,
            thresholds=thresholds, mass_flow_kg_s=mdot,
            notes=("Limiting onset of choking: M=1 at the throat, with subsonic downstream branch.",),
        )

    if regime in (
        FlowRegime.SUPERSONIC_OVEREXPANDED,
        FlowRegime.SUPERSONIC_MATCHED,
        FlowRegime.SUPERSONIC_UNDEREXPANDED,
    ):
        mach = _piecewise_choked_mach(geometry, gas, downstream_branch="supersonic")
        mdot = choked_mass_flow_rate(
            geometry.throat_area_m2, p0, t0, gas.gamma, gas.gas_constant
        )
        mismatch = float(static_properties(
            p0, t0, float(mach[-1]), gas.gamma, gas.gas_constant
        )["pressure_pa"]) - pb
        return _assemble_solution(
            x_m=x, area_m2=area, mach=mach, total_pressure_pa=p0_profile,
            reservoir=reservoir, back_pressure_pa=pb, gas=gas, regime=regime,
            thresholds=thresholds, mass_flow_kg_s=mdot,
            notes=(f"Shock-free supersonic interior; exit static pressure minus back pressure = {mismatch:.6g} Pa.",),
        )

    if regime == FlowRegime.INTERNAL_NORMAL_SHOCK:
        shock_x = locate_normal_shock(pb / p0, geometry, gas)
        return _shock_solution(
            geometry, reservoir, pb, gas, regime, thresholds, shock_x
        )
    if regime == FlowRegime.NORMAL_SHOCK_AT_EXIT:
        return _shock_solution(
            geometry, reservoir, pb, gas, regime, thresholds, float(x[-1])
        )
    raise RuntimeError(f"Unsupported flow regime: {regime.value}")

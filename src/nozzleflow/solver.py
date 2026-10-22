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

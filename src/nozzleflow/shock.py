"""Normal-shock location calculations for an ideal quasi-1D nozzle."""
from __future__ import annotations
import math
from scipy.optimize import brentq
from .geometry import NozzleGeometry
from .models import GasModel
from .regimes import compute_regime_thresholds
from .relations import area_mach_relation, isentropic_ratios, mach_from_area_ratio, normal_shock


def back_pressure_ratio_for_shock_position(
    shock_x_m: float,
    geometry: NozzleGeometry,
    gas: GasModel = GasModel(),
) -> float:
    """Return predicted pb/p0 for a normal shock at the supplied position.

    Upstream flow is isentropic with A* equal to throat area. Normal-shock
    relations determine the downstream state and stagnation-pressure loss.
    Downstream flow is isentropic using the reduced downstream total pressure.
    """
    xs=float(shock_x_m)
    if not math.isfinite(xs) or xs < geometry.throat_x_m or xs > geometry.x_m[-1]:
        raise ValueError("Shock position must lie between the throat and the exit.")
    thresholds=compute_regime_thresholds(geometry,gas)
    area_s=geometry.area_at(xs)
    ar=area_s/geometry.throat_area_m2
    if math.isclose(ar,1.0,rel_tol=0.0,abs_tol=1e-12):
        return thresholds.choking_back_pressure_ratio

    m1=mach_from_area_ratio(ar,"supersonic",gas.gamma)
    jump=normal_shock(m1,gas.gamma)
    p02_p01=jump["stagnation_pressure_ratio"]
    m2=jump["downstream_mach"]
    a_star_2=area_s/area_mach_relation(m2,gas.gamma)
    exit_ratio=geometry.exit_area_m2/a_star_2
    if exit_ratio < 1.0 and not math.isclose(exit_ratio,1.0,abs_tol=1e-12):
        raise RuntimeError("Downstream area ratio is below unity; inconsistent shock state.")
    m_exit_2=mach_from_area_ratio(exit_ratio,"subsonic",gas.gamma)
    return p02_p01*isentropic_ratios(m_exit_2,gas.gamma)["pressure_ratio"]


def locate_normal_shock(
    back_pressure_ratio: float,
    geometry: NozzleGeometry,
    gas: GasModel = GasModel(),
    position_tolerance_m: float = 1e-12,
) -> float:
    """Find an internal normal-shock position for a target ratio pb/p0.

    The target must be strictly between the choking-onset and exit-shock
    thresholds. Equality is classified by the higher-level regime classifier.
    """
    target=float(back_pressure_ratio)
    tol=float(position_tolerance_m)
    if not math.isfinite(target) or target <= 0.0:
        raise ValueError("back_pressure_ratio must be positive and finite.")
    if not math.isfinite(tol) or tol <= 0.0:
        raise ValueError("position_tolerance_m must be positive and finite.")
    limits=compute_regime_thresholds(geometry,gas)
    high=limits.choking_back_pressure_ratio
    low=limits.shock_at_exit_back_pressure_ratio
    if not (low < target < high):
        raise ValueError(f"Internal shock requires {low:.12g} < pb/p0 < {high:.12g}; got {target:.12g}.")
    residual=lambda xs: back_pressure_ratio_for_shock_position(xs,geometry,gas)-target
    return float(brentq(
        residual, geometry.throat_x_m, float(geometry.x_m[-1]),
        xtol=tol, rtol=4.0*2.220446049250313e-16, maxiter=200,
    ))

def shock_position_limits(geometry: NozzleGeometry, gas: GasModel = GasModel()) -> dict[str, float]:
    """Return throat/exit shock coordinates and their limiting pressure ratios."""
    limits=compute_regime_thresholds(geometry,gas)
    return {
        "throat_x_m":geometry.throat_x_m,
        "exit_x_m":float(geometry.x_m[-1]),
        "choking_back_pressure_ratio":limits.choking_back_pressure_ratio,
        "shock_at_exit_back_pressure_ratio":limits.shock_at_exit_back_pressure_ratio,
    }

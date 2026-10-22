"""Post-solve diagnostic checks for nozzle flow solutions."""
from __future__ import annotations
import math
from typing import Any
import numpy as np
from .regimes import FlowRegime
from .solution import NozzleSolution

_PRESSURE_MATCH_REGIMES = {
    FlowRegime.NO_FLOW, FlowRegime.UNCHOKED_SUBSONIC,
    FlowRegime.CHOKED_TRANSITION, FlowRegime.INTERNAL_NORMAL_SHOCK,
    FlowRegime.NORMAL_SHOCK_AT_EXIT, FlowRegime.SUPERSONIC_MATCHED,
}


def audit_solution(solution: NozzleSolution,
    mass_flow_relative_tolerance: float = 1e-7,
    pressure_match_relative_tolerance: float = 1e-7) -> dict[str, Any]:
    """Run invariant checks and return machine-readable pass/fail diagnostics."""
    mtol=float(mass_flow_relative_tolerance)
    ptol=float(pressure_match_relative_tolerance)
    if not math.isfinite(mtol) or mtol < 0.0:
        raise ValueError("mass-flow tolerance must be non-negative and finite.")
    if not math.isfinite(ptol) or ptol < 0.0:
        raise ValueError("pressure tolerance must be non-negative and finite.")
    mdot_error=solution.mass_flow_relative_spread
    pressure_error=abs(solution.exit_pressure_pa-solution.back_pressure_pa)/solution.back_pressure_pa
    checks={
        "finite_profile": bool(all(np.all(np.isfinite(a)) for a in (
            solution.x_m,solution.area_m2,solution.mach,solution.pressure_pa,
            solution.temperature_k,solution.density_kg_m3,solution.velocity_m_s,
            solution.stagnation_pressure_pa))),
        "positive_pressure_temperature_density": bool(
            np.all(solution.pressure_pa>0.0) and np.all(solution.temperature_k>0.0)
            and np.all(solution.density_kg_m3>0.0)),
        "mass_conservation": bool(mdot_error<=mtol),
        "exit_pressure_matches_back_pressure": (
            bool(pressure_error<=ptol) if solution.regime in _PRESSURE_MATCH_REGIMES else None),
    }
    duplicate=np.flatnonzero(np.diff(solution.x_m)==0.0)
    shock_checks=None
    if solution.shock_position_m is not None:
        has_one_jump=duplicate.size==1
        shock_checks={
            "single_duplicate_shock_station":bool(has_one_jump),
            "supersonic_upstream_and_subsonic_downstream":bool(
                has_one_jump and solution.mach[duplicate[0]]>1.0
                and solution.mach[duplicate[0]+1]<1.0),
            "stagnation_pressure_decreases_across_shock":bool(
                has_one_jump and solution.stagnation_pressure_pa[duplicate[0]+1]
                < solution.stagnation_pressure_pa[duplicate[0]]),
            "shock_coordinates_match_metadata":bool(
                has_one_jump and math.isclose(solution.x_m[duplicate[0]],
                solution.shock_position_m,rel_tol=0.0,abs_tol=1e-12)),
        }
        checks["normal_shock_checks"]=all(shock_checks.values())
    required=[v for v in checks.values() if isinstance(v,bool)]
    return {"passed":all(required),"regime":solution.regime.value,
        "mass_flow_relative_spread":mdot_error,"exit_pressure_relative_error":pressure_error,
        "checks":checks,"shock_checks":shock_checks,
        "note":"Invariant checks are verification evidence, not experimental validation."}

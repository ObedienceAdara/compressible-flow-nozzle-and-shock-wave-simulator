import numpy as np
import pytest

from nozzleflow import ReservoirState, audit_solution, nasa_cdv_geometry, solve_nozzle


def test_internal_normal_shock_has_physical_jump_and_passes_audit():
    geometry = nasa_cdv_geometry(501)
    reservoir = ReservoirState(6894.757293168, 100.0 * 5.0 / 9.0)
    solution = solve_nozzle(geometry, reservoir, 0.75 * reservoir.total_pressure_pa)

    duplicated = np.flatnonzero(np.diff(solution.x_m) == 0.0)
    assert duplicated.size == 1
    j = int(duplicated[0])

    assert solution.mach[j] > 1.0
    assert solution.mach[j + 1] < 1.0
    assert solution.pressure_pa[j + 1] > solution.pressure_pa[j]
    assert solution.density_kg_m3[j + 1] > solution.density_kg_m3[j]
    assert solution.temperature_k[j + 1] > solution.temperature_k[j]
    assert solution.stagnation_pressure_pa[j + 1] < solution.stagnation_pressure_pa[j]
    assert solution.x_m[j] == pytest.approx(solution.shock_position_m, abs=1.0e-12)
    assert solution.mass_flow_relative_spread < 1.0e-8

    audit = audit_solution(solution)
    assert audit["passed"] is True
    assert audit["checks"]["normal_shock_checks"] is True

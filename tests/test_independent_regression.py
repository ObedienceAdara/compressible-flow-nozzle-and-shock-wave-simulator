import math

import pytest

from nozzleflow import ReservoirState, nasa_cdv_geometry, solve_nozzle
from nozzleflow.regimes import compute_regime_thresholds


def _isentropic_pressure_ratio(mach, gamma):
    temperature_ratio = 1.0 / (1.0 + 0.5 * (gamma - 1.0) * mach**2)
    return temperature_ratio ** (gamma / (gamma - 1.0))


def test_critical_pressure_ratios_match_direct_perfect_gas_equations():
    geometry = nasa_cdv_geometry(301)
    gamma = 1.4
    thresholds = compute_regime_thresholds(geometry)

    exit_area_ratio = geometry.exit_area_m2 / geometry.throat_area_m2
    assert exit_area_ratio == pytest.approx(1.5, abs=1.0e-12)

    m_sub = thresholds.subsonic_exit_mach_at_choking
    m_sup = thresholds.supersonic_exit_mach
    p_sub = _isentropic_pressure_ratio(m_sub, gamma)
    p_sup = _isentropic_pressure_ratio(m_sup, gamma)
    shock_pressure_ratio = 1.0 + 2.0 * gamma / (gamma + 1.0) * (m_sup**2 - 1.0)

    assert thresholds.choking_back_pressure_ratio == pytest.approx(p_sub, rel=1.0e-12)
    assert thresholds.isentropic_supersonic_exit_pressure_ratio == pytest.approx(p_sup, rel=1.0e-12)
    assert thresholds.shock_at_exit_back_pressure_ratio == pytest.approx(
        p_sup * shock_pressure_ratio, rel=1.0e-12
    )


def test_nasa_p75_shock_location_and_choked_mass_flow_regress_to_baseline():
    geometry = nasa_cdv_geometry(501)
    p0 = 6894.757293168
    t0 = 100.0 * 5.0 / 9.0
    gamma = 1.4
    gas_constant = 287.05
    reservoir = ReservoirState(p0, t0)
    solution = solve_nozzle(geometry, reservoir, 0.75 * p0)

    expected_mdot = (
        geometry.throat_area_m2
        * p0
        / math.sqrt(t0)
        * math.sqrt(gamma / gas_constant)
        * (2.0 / (gamma + 1.0)) ** ((gamma + 1.0) / (2.0 * (gamma - 1.0)))
    )
    assert solution.mass_flow_rate_kg_s == pytest.approx(expected_mdot, rel=1.0e-12)
    assert solution.mass_flow_rate_kg_s == pytest.approx(0.0241192707545, rel=1.0e-10)
    assert solution.shock_position_m / 0.0254 == pytest.approx(7.5622864008, abs=2.0e-5)
    assert solution.exit_pressure_pa == pytest.approx(0.75 * p0, rel=2.0e-8)

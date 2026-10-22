import numpy as np
import pytest

from nozzleflow import (
    FlowRegime, GasModel, ReservoirState, nasa_cdv_geometry, solve_nozzle,
)
from nozzleflow.regimes import compute_regime_thresholds


@pytest.fixture
def nasa_case():
    geometry=nasa_cdv_geometry(501)
    reservoir=ReservoirState(total_pressure_pa=6894.757293168,total_temperature_k=100.0*5.0/9.0)
    return geometry,reservoir


def test_nasa_p89_case_is_unchoked_and_matches_exit_pressure(nasa_case):
    geometry,reservoir=nasa_case
    result=solve_nozzle(geometry,reservoir,0.89*reservoir.total_pressure_pa)
    assert result.regime is FlowRegime.UNCHOKED_SUBSONIC
    assert result.exit_pressure_pa == pytest.approx(0.89*reservoir.total_pressure_pa,rel=1e-9)
    assert result.mach.max() < 1.0
    assert result.mass_flow_rate_kg_s > 0.0
    assert result.mass_flow_relative_spread < 1e-9


def test_nasa_p16_case_is_supersonic_inside_and_pressure_mismatch_is_allowed(nasa_case):
    geometry,reservoir=nasa_case
    result=solve_nozzle(geometry,reservoir,0.16*reservoir.total_pressure_pa)
    assert result.regime is FlowRegime.SUPERSONIC_UNDEREXPANDED
    assert result.mach[geometry.throat_index] == pytest.approx(1.0)
    assert result.mach[-1] > 1.0
    assert result.exit_pressure_pa/reservoir.total_pressure_pa == pytest.approx(
        result.thresholds.isentropic_supersonic_exit_pressure_ratio,rel=1e-10
    )
    assert result.mass_flow_relative_spread < 1e-9


def test_choked_transition_has_sonic_throat_and_subsonic_exit(nasa_case):
    geometry,reservoir=nasa_case
    thresholds=compute_regime_thresholds(geometry)
    result=solve_nozzle(geometry,reservoir,thresholds.choking_back_pressure_ratio*reservoir.total_pressure_pa)
    assert result.regime is FlowRegime.CHOKED_TRANSITION
    assert result.mach[geometry.throat_index] == pytest.approx(1.0)
    assert result.exit_mach < 1.0
    assert result.mass_flow_relative_spread < 1e-9


def test_equal_reservoir_pressure_returns_zero_flow_limit(nasa_case):
    geometry,reservoir=nasa_case
    result=solve_nozzle(geometry,reservoir,reservoir.total_pressure_pa)
    assert result.regime is FlowRegime.NO_FLOW
    assert result.mass_flow_rate_kg_s == 0.0
    assert result.mach.max() == 0.0


def test_back_pressure_above_reservoir_pressure_is_rejected(nasa_case):
    geometry,reservoir=nasa_case
    with pytest.raises(ValueError):
        solve_nozzle(geometry,reservoir,1.01*reservoir.total_pressure_pa)



def test_nasa_p75_case_solves_internal_shock_and_matches_back_pressure(nasa_case):
    geometry,reservoir=nasa_case
    pb=0.75*reservoir.total_pressure_pa
    result=solve_nozzle(geometry,reservoir,pb)
    assert result.regime is FlowRegime.INTERNAL_NORMAL_SHOCK
    assert result.shock_position_m is not None
    assert result.shock_position_m/0.0254 == pytest.approx(7.5622864,abs=2e-5)
    assert result.exit_pressure_pa == pytest.approx(pb,rel=2e-8)
    duplicate=np.flatnonzero(np.diff(result.x_m)==0.0)
    assert duplicate.size == 1
    assert result.mach[duplicate[0]] > 1.0
    assert result.mach[duplicate[0]+1] < 1.0
    assert result.stagnation_pressure_pa[duplicate[0]+1] < result.stagnation_pressure_pa[duplicate[0]]
    assert result.mass_flow_relative_spread < 1e-8


def test_shock_at_exit_boundary_reports_exit_static_pressure_equal_to_back_pressure(nasa_case):
    geometry,reservoir=nasa_case
    thresholds=compute_regime_thresholds(geometry)
    pb=thresholds.shock_at_exit_back_pressure_ratio*reservoir.total_pressure_pa
    result=solve_nozzle(geometry,reservoir,pb)
    assert result.regime is FlowRegime.NORMAL_SHOCK_AT_EXIT
    assert result.shock_position_m == pytest.approx(geometry.x_m[-1])
    assert result.exit_pressure_pa == pytest.approx(pb,rel=1e-8)
    assert result.mach[-2] > 1.0
    assert result.mach[-1] < 1.0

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
    assert result.regime is FlowRegime.SUPERSONIC_MATCHED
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

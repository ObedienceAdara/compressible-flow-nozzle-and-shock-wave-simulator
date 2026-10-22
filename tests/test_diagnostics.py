import pytest
from nozzleflow import FlowRegime, ReservoirState, audit_solution, nasa_cdv_geometry, solve_nozzle


@pytest.fixture
def case():
    geometry=nasa_cdv_geometry(501)
    reservoir=ReservoirState(6894.757293168,100.0*5.0/9.0)
    return geometry,reservoir


@pytest.mark.parametrize(("ratio","expected"),[
    (0.89,FlowRegime.UNCHOKED_SUBSONIC),
    (0.75,FlowRegime.INTERNAL_NORMAL_SHOCK),
    (0.16,FlowRegime.SUPERSONIC_UNDEREXPANDED),
])
def test_audit_passes_for_nasa_reference_conditions(case,ratio,expected):
    geometry,reservoir=case
    result=solve_nozzle(geometry,reservoir,ratio*reservoir.total_pressure_pa)
    audit=audit_solution(result)
    assert result.regime is expected
    assert audit["passed"],audit
    assert audit["checks"]["mass_conservation"]
    if expected is FlowRegime.INTERNAL_NORMAL_SHOCK:
        assert audit["checks"]["normal_shock_checks"]


def test_audit_does_not_require_external_pressure_match_for_overexpanded_exit(case):
    geometry,reservoir=case
    result=solve_nozzle(geometry,reservoir,0.30*reservoir.total_pressure_pa)
    audit=audit_solution(result)
    assert result.regime is FlowRegime.SUPERSONIC_OVEREXPANDED
    assert audit["checks"]["exit_pressure_matches_back_pressure"] is None


def test_audit_rejects_negative_tolerances(case):
    geometry,reservoir=case
    result=solve_nozzle(geometry,reservoir,0.89*reservoir.total_pressure_pa)
    with pytest.raises(ValueError):
        audit_solution(result,mass_flow_relative_tolerance=-1.0)

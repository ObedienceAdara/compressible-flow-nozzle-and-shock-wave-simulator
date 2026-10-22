import pytest
from nozzleflow import FlowRegime, GasModel, ReservoirState, nasa_cdv_geometry
from nozzleflow.regimes import classify_regime, compute_regime_thresholds


@pytest.fixture
def inputs():
    geometry=nasa_cdv_geometry(101)
    reservoir=ReservoirState(200_000.0,300.0)
    thresholds=compute_regime_thresholds(geometry,GasModel())
    return reservoir,thresholds


def test_pressure_thresholds_are_ordered_and_dimensionless(inputs):
    _,t=inputs
    assert 1.0 > t.choking_back_pressure_ratio
    assert t.choking_back_pressure_ratio > t.shock_at_exit_back_pressure_ratio
    assert t.shock_at_exit_back_pressure_ratio > t.isentropic_supersonic_exit_pressure_ratio > 0.0


@pytest.mark.parametrize(("ratio","expected"),[
    (1.0,FlowRegime.NO_FLOW),
    (0.95,FlowRegime.UNCHOKED_SUBSONIC),
    (None,FlowRegime.CHOKED_TRANSITION),
    (None,FlowRegime.INTERNAL_NORMAL_SHOCK),
    (None,FlowRegime.NORMAL_SHOCK_AT_EXIT),
    (None,FlowRegime.SUPERSONIC_OVEREXPANDED),
    (None,FlowRegime.SUPERSONIC_MATCHED),
    (None,FlowRegime.SUPERSONIC_UNDEREXPANDED),
])
def test_classifier_all_regimes(inputs,ratio,expected):
    reservoir,thresholds=inputs
    if expected is FlowRegime.CHOKED_TRANSITION:
        ratio=thresholds.choking_back_pressure_ratio
    elif expected is FlowRegime.INTERNAL_NORMAL_SHOCK:
        ratio=(thresholds.choking_back_pressure_ratio+thresholds.shock_at_exit_back_pressure_ratio)/2
    elif expected is FlowRegime.NORMAL_SHOCK_AT_EXIT:
        ratio=thresholds.shock_at_exit_back_pressure_ratio
    elif expected is FlowRegime.SUPERSONIC_OVEREXPANDED:
        ratio=(thresholds.shock_at_exit_back_pressure_ratio+thresholds.isentropic_supersonic_exit_pressure_ratio)/2
    elif expected is FlowRegime.SUPERSONIC_MATCHED:
        ratio=thresholds.isentropic_supersonic_exit_pressure_ratio
    elif expected is FlowRegime.SUPERSONIC_UNDEREXPANDED:
        ratio=thresholds.isentropic_supersonic_exit_pressure_ratio/2
    result=classify_regime(ratio*reservoir.total_pressure_pa,reservoir,thresholds)
    assert result is expected


def test_classifier_rejects_back_pressure_above_reservoir_total(inputs):
    reservoir,thresholds=inputs
    with pytest.raises(ValueError):
        classify_regime(1.001*reservoir.total_pressure_pa,reservoir,thresholds)

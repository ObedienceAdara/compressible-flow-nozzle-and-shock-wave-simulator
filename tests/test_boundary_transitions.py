import pytest

from nozzleflow import FlowRegime, GasModel, ReservoirState, nasa_cdv_geometry, solve_nozzle
from nozzleflow.regimes import compute_regime_thresholds


@pytest.fixture
def case():
    geometry = nasa_cdv_geometry(301)
    reservoir = ReservoirState(200_000.0, 300.0)
    thresholds = compute_regime_thresholds(geometry, GasModel())
    return geometry, reservoir, thresholds


@pytest.mark.parametrize(
    ("threshold_name", "above_expected", "below_expected"),
    [
        (
            "choking_back_pressure_ratio",
            FlowRegime.UNCHOKED_SUBSONIC,
            FlowRegime.INTERNAL_NORMAL_SHOCK,
        ),
        (
            "shock_at_exit_back_pressure_ratio",
            FlowRegime.INTERNAL_NORMAL_SHOCK,
            FlowRegime.SUPERSONIC_OVEREXPANDED,
        ),
        (
            "isentropic_supersonic_exit_pressure_ratio",
            FlowRegime.SUPERSONIC_OVEREXPANDED,
            FlowRegime.SUPERSONIC_UNDEREXPANDED,
        ),
    ],
)
def test_classifier_transitions_on_each_side_of_threshold(
    case, threshold_name, above_expected, below_expected
):
    geometry, reservoir, thresholds = case
    threshold = getattr(thresholds, threshold_name)
    epsilon = 1.0e-5

    above = solve_nozzle(
        geometry, reservoir, reservoir.total_pressure_pa * threshold * (1.0 + epsilon)
    )
    below = solve_nozzle(
        geometry, reservoir, reservoir.total_pressure_pa * threshold * (1.0 - epsilon)
    )

    assert above.regime is above_expected
    assert below.regime is below_expected


def test_threshold_equalities_keep_the_documented_boundary_labels(case):
    geometry, reservoir, thresholds = case
    expected = [
        (thresholds.choking_back_pressure_ratio, FlowRegime.CHOKED_TRANSITION),
        (thresholds.shock_at_exit_back_pressure_ratio, FlowRegime.NORMAL_SHOCK_AT_EXIT),
        (thresholds.isentropic_supersonic_exit_pressure_ratio, FlowRegime.SUPERSONIC_MATCHED),
    ]
    for ratio, expected_regime in expected:
        solution = solve_nozzle(geometry, reservoir, reservoir.total_pressure_pa * ratio)
        assert solution.regime is expected_regime

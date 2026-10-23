import pytest

from nozzleflow import GasModel, nasa_cdv_geometry
from nozzleflow.shock import back_pressure_ratio_for_shock_position, locate_normal_shock


@pytest.fixture
def geometry():
    return nasa_cdv_geometry(301)


@pytest.mark.parametrize("target_ratio", [0.82, 0.75, 0.68])
def test_tighter_position_tolerance_stabilizes_shock_location(geometry, target_ratio):
    gas = GasModel()
    default_tolerance = locate_normal_shock(
        target_ratio, geometry, gas, position_tolerance_m=1.0e-8
    )
    tight_tolerance = locate_normal_shock(
        target_ratio, geometry, gas, position_tolerance_m=1.0e-12
    )

    assert abs(default_tolerance - tight_tolerance) <= 2.0e-8
    recovered_ratio = back_pressure_ratio_for_shock_position(tight_tolerance, geometry, gas)
    assert recovered_ratio == pytest.approx(target_ratio, abs=1.0e-10)


def test_shock_position_moves_downstream_as_back_pressure_falls(geometry):
    near_throat = locate_normal_shock(0.82, geometry)
    mid_nozzle = locate_normal_shock(0.75, geometry)
    near_exit = locate_normal_shock(0.68, geometry)

    assert near_throat < mid_nozzle < near_exit

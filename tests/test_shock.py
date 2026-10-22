import pytest
from nozzleflow.geometry import nasa_cdv_geometry
from nozzleflow.regimes import compute_regime_thresholds
from nozzleflow.shock import back_pressure_ratio_for_shock_position, locate_normal_shock


@pytest.fixture
def geometry():
    return nasa_cdv_geometry(501)


def test_shock_pressure_limits_match_choking_and_exit_thresholds(geometry):
    limits=compute_regime_thresholds(geometry)
    assert back_pressure_ratio_for_shock_position(geometry.throat_x_m,geometry) == pytest.approx(
        limits.choking_back_pressure_ratio,abs=1e-12)
    assert back_pressure_ratio_for_shock_position(float(geometry.x_m[-1]),geometry) == pytest.approx(
        limits.shock_at_exit_back_pressure_ratio,rel=1e-10)


def test_nasa_cdv_back_pressure_point_seven_five_places_shock_at_reference_location(geometry):
    xs=locate_normal_shock(0.75,geometry)
    assert xs/0.0254 == pytest.approx(7.5622864,abs=2e-5)
    assert back_pressure_ratio_for_shock_position(xs,geometry) == pytest.approx(0.75,abs=1e-10)


@pytest.mark.parametrize("ratio",[0.1,0.99,1.0])
def test_shock_root_rejects_pressure_outside_internal_shock_interval(geometry,ratio):
    with pytest.raises(ValueError):
        locate_normal_shock(ratio,geometry)


def test_shock_position_rejects_upstream_of_throat_and_beyond_exit(geometry):
    with pytest.raises(ValueError):
        back_pressure_ratio_for_shock_position(geometry.throat_x_m-1e-4,geometry)
    with pytest.raises(ValueError):
        back_pressure_ratio_for_shock_position(float(geometry.x_m[-1])+1e-4,geometry)

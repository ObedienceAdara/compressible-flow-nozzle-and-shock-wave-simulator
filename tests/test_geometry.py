import numpy as np
import pytest

from nozzleflow.geometry import nasa_cdv_area


def test_nasa_cdv_area_matches_published_inlet_throat_and_exit():
    assert nasa_cdv_area(0.0) == pytest.approx(2.5)
    assert nasa_cdv_area(5.0) == pytest.approx(1.0)
    assert nasa_cdv_area(10.0) == pytest.approx(1.5)


def test_nasa_cdv_area_supports_arrays_and_preserves_shape():
    x = np.array([0.0, 5.0, 10.0])
    areas = nasa_cdv_area(x)
    assert areas.shape == x.shape
    np.testing.assert_allclose(areas, [2.5, 1.0, 1.5], rtol=0.0, atol=1e-12)


@pytest.mark.parametrize("x", [-0.1, 10.1, float("nan"), float("inf")])
def test_nasa_cdv_area_rejects_coordinates_outside_documented_domain(x):
    with pytest.raises(ValueError):
        nasa_cdv_area(x)


def test_nasa_geometry_area_callable_matches_sampled_values():
    from nozzleflow.geometry import nasa_cdv_geometry
    geometry = nasa_cdv_geometry(101)
    for x, area in zip(geometry.x_m, geometry.area_m2, strict=True):
        assert geometry.area_at(float(x)) == pytest.approx(float(area), rel=1e-12)

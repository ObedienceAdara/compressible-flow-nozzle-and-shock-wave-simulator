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

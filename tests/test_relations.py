import math

import pytest

from nozzleflow.relations import (
    area_mach_relation,
    choked_mass_flow_rate,
    isentropic_ratios,
    mach_from_area_ratio,
    mass_flow_rate,
    normal_shock,
    static_properties,
)


def test_area_mach_relation_is_unity_at_sonic_condition():
    assert area_mach_relation(1.0) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize("branch,expected_range", [
    ("subsonic", (0.0, 1.0)),
    ("supersonic", (1.0, math.inf)),
])
def test_area_mach_solver_round_trips_both_branches(branch, expected_range):
    mach = mach_from_area_ratio(1.5, branch=branch)
    assert expected_range[0] < mach < expected_range[1]
    assert area_mach_relation(mach) == pytest.approx(1.5, rel=1e-10)


def test_area_ratio_one_returns_sonic_solution():
    assert mach_from_area_ratio(1.0, branch="subsonic") == 1.0
    assert mach_from_area_ratio(1.0, branch="supersonic") == 1.0


@pytest.mark.parametrize("area_ratio", [0.0, -1.0, 0.9])
def test_area_mach_solver_rejects_invalid_area_ratio(area_ratio):
    with pytest.raises(ValueError):
        mach_from_area_ratio(area_ratio, branch="subsonic")


def test_area_mach_solver_rejects_unknown_branch():
    with pytest.raises(ValueError):
        mach_from_area_ratio(1.5, branch="transonic")


def test_isentropic_ratios_at_stagnation_and_sonic_conditions():
    stagnation = isentropic_ratios(0.0)
    assert stagnation["temperature_ratio"] == pytest.approx(1.0)
    assert stagnation["pressure_ratio"] == pytest.approx(1.0)
    assert stagnation["density_ratio"] == pytest.approx(1.0)

    sonic = isentropic_ratios(1.0)
    assert sonic["temperature_ratio"] == pytest.approx(2.0 / 2.4)
    assert sonic["pressure_ratio"] == pytest.approx((2.0 / 2.4) ** 3.5)
    assert sonic["density_ratio"] == pytest.approx((2.0 / 2.4) ** 2.5)


def test_static_state_uses_ideal_gas_equation_of_state():
    state = static_properties(200_000.0, 300.0, 0.5)
    assert state["pressure_pa"] > 0.0
    assert state["temperature_k"] > 0.0
    assert state["density_kg_m3"] == pytest.approx(
        state["pressure_pa"] / (287.05 * state["temperature_k"])
    )
    assert state["velocity_m_s"] == pytest.approx(
        0.5 * state["speed_of_sound_m_s"]
    )


def test_zero_mach_static_state_matches_stagnation_state():
    state = static_properties(200_000.0, 300.0, 0.0)
    assert state["pressure_pa"] == pytest.approx(200_000.0)
    assert state["temperature_k"] == pytest.approx(300.0)
    assert state["velocity_m_s"] == 0.0


def test_choked_mass_flow_matches_mass_flow_at_mach_one():
    area = 0.01
    p0 = 200_000.0
    t0 = 300.0
    expected = choked_mass_flow_rate(area, p0, t0)
    actual = mass_flow_rate(area, p0, t0, mach=1.0)
    assert actual == pytest.approx(expected, rel=1e-12)


def test_normal_shock_at_mach_two_matches_classical_perfect_gas_values():
    shock = normal_shock(2.0)
    assert shock["downstream_mach"] == pytest.approx(1.0 / math.sqrt(3.0))
    assert shock["pressure_ratio"] == pytest.approx(4.5)
    assert shock["density_ratio"] == pytest.approx(8.0 / 3.0)
    assert shock["temperature_ratio"] == pytest.approx(1.6875)
    assert 0.0 < shock["stagnation_pressure_ratio"] < 1.0


@pytest.mark.parametrize("mach", [0.0, 1.0, 0.99])
def test_normal_shock_requires_supersonic_upstream_mach(mach):
    with pytest.raises(ValueError):
        normal_shock(mach)


def test_invalid_gamma_is_rejected():
    with pytest.raises(ValueError):
        isentropic_ratios(2.0, gamma=1.0)


def test_static_state_at_zero_mach_returns_stagnation_state():
    state = static_properties(150_000.0, 290.0, 0.0)
    assert state["pressure_pa"] == pytest.approx(150_000.0)
    assert state["temperature_k"] == pytest.approx(290.0)
    assert state["velocity_m_s"] == 0.0
    assert state["pressure_ratio"] == pytest.approx(1.0)


def test_pressure_ratio_inversion_recovers_mach():
    from nozzleflow.relations import mach_from_pressure_ratio

    for mach in (0.0, 0.2, 0.8, 1.0, 2.0, 3.0):
        ratio = isentropic_ratios(mach)["pressure_ratio"]
        assert mach_from_pressure_ratio(ratio) == pytest.approx(mach, abs=1e-9)

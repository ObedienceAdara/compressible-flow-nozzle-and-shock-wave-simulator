"""Analytical perfect-gas relations for compressible nozzle flow.

Dimensional inputs use SI units: Pa, K, m², kg/(m·s), and m/s.
Pressure and temperature ratios are dimensionless. These relations describe
isentropic regions and ideal normal shocks; they are not a CFD solver.
"""

from __future__ import annotations

import math
from typing import Literal

from scipy.optimize import brentq

GAMMA_AIR = 1.4
GAS_CONSTANT_AIR = 287.05  # J/(kg K)


def _positive_finite(value: float, name: str) -> float:
    """Return a scalar as float after checking that it is positive and finite."""
    value = float(value)
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be positive and finite.")
    return value


def _nonnegative_finite(value: float, name: str) -> float:
    """Return a finite scalar greater than or equal to zero."""
    value = float(value)
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be non-negative and finite.")
    return value


def _validate_gamma(gamma: float) -> float:
    gamma = float(gamma)
    if not math.isfinite(gamma) or gamma <= 1.0:
        raise ValueError("gamma must be finite and greater than 1.")
    return gamma


def area_mach_relation(mach: float, gamma: float = GAMMA_AIR) -> float:
    """Return A/A* for a Mach number in quasi-1D isentropic perfect-gas flow.

    The Mach number must be greater than zero. The function is singular at
    M = 0 because A/A* tends to infinity.
    """
    mach = _positive_finite(mach, "mach")
    gamma = _validate_gamma(gamma)
    term = 2.0 / (gamma + 1.0) * (1.0 + 0.5 * (gamma - 1.0) * mach**2)
    exponent = (gamma + 1.0) / (2.0 * (gamma - 1.0))
    return term**exponent / mach


def mach_from_area_ratio(
    area_ratio: float,
    branch: Literal["subsonic", "supersonic"],
    gamma: float = GAMMA_AIR,
) -> float:
    """Solve the area–Mach relation for a selected physical branch.

    area_ratio is A/A*, so values below one are inadmissible in this
    ideal isentropic nozzle relation. For A/A* = 1, the sonic solution M = 1
    is returned for either branch.
    """
    area_ratio = _positive_finite(area_ratio, "area_ratio")
    gamma = _validate_gamma(gamma)
    if branch not in ("subsonic", "supersonic"):
        raise ValueError("branch must be 'subsonic' or 'supersonic'.")
    if area_ratio < 1.0 and not math.isclose(area_ratio, 1.0, abs_tol=1e-12):
        raise ValueError("area_ratio = A/A* cannot be less than 1.")
    if math.isclose(area_ratio, 1.0, rel_tol=0.0, abs_tol=1e-12):
        return 1.0

    residual = lambda mach: area_mach_relation(mach, gamma) - area_ratio
    if branch == "subsonic":
        return float(brentq(residual, 1.0e-10, 1.0 - 1.0e-9, xtol=1e-12))

    upper = 2.0
    while residual(upper) < 0.0:
        upper *= 2.0
        if upper > 1.0e6:
            raise ValueError("Could not bracket the supersonic area–Mach solution.")
    return float(brentq(residual, 1.0 + 1.0e-9, upper, xtol=1e-12))


def isentropic_ratios(mach: float, gamma: float = GAMMA_AIR) -> dict[str, float]:
    """Return static-to-stagnation T, p, and density ratios at the specified Mach.

    Keys are temperature_ratio, pressure_ratio and density_ratio.
    Mach zero is permitted and returns unity ratios for the stagnation state.
    The model assumes a calorically perfect gas and an isentropic local state.
    """
    mach = _nonnegative_finite(mach, "mach")
    gamma = _validate_gamma(gamma)
    temperature_ratio = 1.0 / (1.0 + 0.5 * (gamma - 1.0) * mach**2)
    pressure_ratio = temperature_ratio ** (gamma / (gamma - 1.0))
    density_ratio = temperature_ratio ** (1.0 / (gamma - 1.0))
    return {
        "temperature_ratio": temperature_ratio,
        "pressure_ratio": pressure_ratio,
        "density_ratio": density_ratio,
    }


def static_properties(
    stagnation_pressure: float,
    stagnation_temperature: float,
    mach: float,
    gamma: float = GAMMA_AIR,
    gas_constant: float = GAS_CONSTANT_AIR,
) -> dict[str, float]:
    """Calculate a perfect-gas static state from stagnation state and Mach.

    Inputs: stagnation pressure in Pa, stagnation temperature in K. Returned
    dimensional properties use Pa, K, kg/m³, and m/s. Mach zero is permitted.
    """
    p0 = _positive_finite(stagnation_pressure, "stagnation_pressure")
    t0 = _positive_finite(stagnation_temperature, "stagnation_temperature")
    gas_constant = _positive_finite(gas_constant, "gas_constant")
    mach = _nonnegative_finite(mach, "mach")
    gamma = _validate_gamma(gamma)
    ratios = isentropic_ratios(mach, gamma)

    pressure = p0 * ratios["pressure_ratio"]
    temperature = t0 * ratios["temperature_ratio"]
    density = pressure / (gas_constant * temperature)
    sound_speed = math.sqrt(gamma * gas_constant * temperature)
    velocity = mach * sound_speed
    return {
        "pressure_pa": pressure,
        "temperature_k": temperature,
        "density_kg_m3": density,
        "speed_of_sound_m_s": sound_speed,
        "velocity_m_s": velocity,
        **ratios,
    }


def mass_flow_rate(
    area: float,
    stagnation_pressure: float,
    stagnation_temperature: float,
    mach: float,
    gamma: float = GAMMA_AIR,
    gas_constant: float = GAS_CONSTANT_AIR,
) -> float:
    """Return isentropic mass flow in kg/s for area in m² and SI state inputs."""
    area = _positive_finite(area, "area")
    state = static_properties(
        stagnation_pressure,
        stagnation_temperature,
        mach,
        gamma,
        gas_constant,
    )
    return area * state["density_kg_m3"] * state["velocity_m_s"]


def choked_mass_flow_rate(
    throat_area: float,
    stagnation_pressure: float,
    stagnation_temperature: float,
    gamma: float = GAMMA_AIR,
    gas_constant: float = GAS_CONSTANT_AIR,
) -> float:
    """Return ideal choked mass flow in kg/s (M = 1 at the critical area)."""
    area = _positive_finite(throat_area, "throat_area")
    p0 = _positive_finite(stagnation_pressure, "stagnation_pressure")
    t0 = _positive_finite(stagnation_temperature, "stagnation_temperature")
    gas_constant = _positive_finite(gas_constant, "gas_constant")
    gamma = _validate_gamma(gamma)

    critical_factor = (2.0 / (gamma + 1.0)) ** (
        (gamma + 1.0) / (2.0 * (gamma - 1.0))
    )
    return area * p0 / math.sqrt(t0) * math.sqrt(gamma / gas_constant) * critical_factor


def normal_shock(
    upstream_mach: float,
    gamma: float = GAMMA_AIR,
) -> dict[str, float]:
    """Return ideal normal-shock jump ratios for a supersonic upstream state.

    Returns downstream Mach, static pressure/density/temperature ratios, and
    stagnation-pressure ratio. Ratios are downstream divided by upstream.
    The shock is adiabatic and has no heat addition or shaft work.
    """
    m1 = _positive_finite(upstream_mach, "upstream_mach")
    gamma = _validate_gamma(gamma)
    if m1 <= 1.0:
        raise ValueError("A normal shock requires upstream_mach > 1.")

    m1_sq = m1**2
    m2_sq = (1.0 + 0.5 * (gamma - 1.0) * m1_sq) / (
        gamma * m1_sq - 0.5 * (gamma - 1.0)
    )
    m2 = math.sqrt(m2_sq)
    pressure_ratio = 1.0 + (2.0 * gamma / (gamma + 1.0)) * (m1_sq - 1.0)
    density_ratio = ((gamma + 1.0) * m1_sq) / (
        (gamma - 1.0) * m1_sq + 2.0
    )
    temperature_ratio = pressure_ratio / density_ratio

    total_pressure_ratio = pressure_ratio * (
        (1.0 + 0.5 * (gamma - 1.0) * m2_sq)
        / (1.0 + 0.5 * (gamma - 1.0) * m1_sq)
    ) ** (gamma / (gamma - 1.0))

    return {
        "downstream_mach": m2,
        "pressure_ratio": pressure_ratio,
        "density_ratio": density_ratio,
        "temperature_ratio": temperature_ratio,
        "stagnation_pressure_ratio": total_pressure_ratio,
    }



def mach_from_pressure_ratio(
    static_to_stagnation_pressure_ratio: float,
    gamma: float = GAMMA_AIR,
) -> float:
    """Invert isentropic p/p0 and return the non-negative Mach number.

    The ratio must lie in (0, 1]. A ratio of exactly one is the stagnation
    limit M = 0, which is useful for defining the zero-through-flow boundary.
    """
    ratio = float(static_to_stagnation_pressure_ratio)
    gamma = _validate_gamma(gamma)
    if not math.isfinite(ratio) or ratio <= 0.0 or ratio > 1.0:
        raise ValueError("static_to_stagnation_pressure_ratio must lie in (0, 1].")
    temperature_ratio = ratio ** ((gamma - 1.0) / gamma)
    mach_squared = (2.0 / (gamma - 1.0)) * (1.0 / temperature_ratio - 1.0)
    return math.sqrt(max(0.0, mach_squared))

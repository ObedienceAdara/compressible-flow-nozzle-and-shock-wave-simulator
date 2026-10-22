"""Reference and user-defined nozzle geometries.

Computational geometry arrays use SI units (metres and square metres).
The legacy nasa_cdv_area helper intentionally retains inches as its unit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
from numpy.typing import ArrayLike, NDArray

INCH_TO_M = 0.0254
INCH2_TO_M2 = INCH_TO_M**2


def nasa_cdv_area(x_in: ArrayLike) -> float | NDArray[np.float64]:
    """Return the NASA CDV reference nozzle area in in² for x in inches."""
    x = np.asarray(x_in, dtype=float)
    if not np.all(np.isfinite(x)):
        raise ValueError("x_in must contain only finite values.")
    if np.any((x < 0.0) | (x > 10.0)):
        raise ValueError("The NASA CDV geometry is defined for 0 <= x_in <= 10.")
    area = np.where(
        x < 5.0,
        1.75 - 0.75 * np.cos((0.2 * x - 1.0) * math.pi),
        1.25 - 0.25 * np.cos((0.2 * x - 1.0) * math.pi),
    )
    if x.ndim == 0:
        return float(area)
    return np.asarray(area, dtype=float)


@dataclass(frozen=True)
class NozzleGeometry:
    """One-dimensional nozzle geometry in SI units.

    The throat is the unique minimum-area station and must be internal to the
    domain. If provided, area_function evaluates the continuous area law off
    grid; otherwise linear interpolation is used.
    """

    x_m: NDArray[np.float64]
    area_m2: NDArray[np.float64]
    area_function: Callable[[float], float] | None = None
    name: str = "User-defined nozzle"

    def __post_init__(self) -> None:
        x = np.asarray(self.x_m, dtype=float).copy()
        area = np.asarray(self.area_m2, dtype=float).copy()
        if x.ndim != 1 or area.ndim != 1 or x.size != area.size:
            raise ValueError("x_m and area_m2 must be 1-D arrays of equal length.")
        if x.size < 3:
            raise ValueError("A nozzle geometry requires at least three stations.")
        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(area)):
            raise ValueError("Geometry values must all be finite.")
        if np.any(np.diff(x) <= 0.0):
            raise ValueError("x_m must be strictly increasing.")
        if np.any(area <= 0.0):
            raise ValueError("All cross-sectional areas must be positive.")
        minima = np.flatnonzero(np.isclose(area, np.min(area), rtol=1e-12, atol=1e-15))
        if minima.size != 1:
            raise ValueError("Sampled geometry must contain one unique minimum-area throat.")
        if minima[0] in (0, x.size - 1):
            raise ValueError("The nozzle throat must be inside the inlet/exit domain.")
        if not self.name.strip():
            raise ValueError("Geometry name must not be empty.")
        if self.area_function is not None:
            test_area = float(self.area_function(float(x[minima[0]])))
            if not math.isfinite(test_area) or test_area <= 0.0:
                raise ValueError("area_function must return positive finite areas.")
            if not math.isclose(test_area, float(area[minima[0]]), rel_tol=1e-7, abs_tol=1e-12):
                raise ValueError("area_function does not match the sampled throat area.")
        x.setflags(write=False)
        area.setflags(write=False)
        object.__setattr__(self, "x_m", x)
        object.__setattr__(self, "area_m2", area)

    @property
    def throat_index(self) -> int:
        return int(np.argmin(self.area_m2))

    @property
    def throat_x_m(self) -> float:
        return float(self.x_m[self.throat_index])

    @property
    def throat_area_m2(self) -> float:
        return float(self.area_m2[self.throat_index])

    @property
    def exit_area_m2(self) -> float:
        return float(self.area_m2[-1])

    @property
    def inlet_area_m2(self) -> float:
        return float(self.area_m2[0])

    def area_at(self, x_m: float) -> float:
        """Evaluate area at a coordinate inside the domain (m -> m²)."""
        x_m = float(x_m)
        if not math.isfinite(x_m) or x_m < self.x_m[0] or x_m > self.x_m[-1]:
            raise ValueError("Requested coordinate is outside the nozzle domain.")
        value = (
            float(self.area_function(x_m))
            if self.area_function is not None
            else float(np.interp(x_m, self.x_m, self.area_m2))
        )
        if not math.isfinite(value) or value <= 0.0:
            raise ValueError("Area evaluation must be positive and finite.")
        return value


def nasa_cdv_geometry(n_points: int = 501) -> NozzleGeometry:
    """Return NASA's CDV verification nozzle sampled in SI units.

    Published dimensions: x = 0..10 in, throat at x = 5 in, inlet area
    2.5 in², throat area 1.0 in², and exit area 1.5 in². The exact piecewise
    cosine law is retained for off-grid shock-location root evaluations.
    """
    if isinstance(n_points, bool) or int(n_points) != n_points or n_points < 3:
        raise ValueError("n_points must be an integer >= 3.")
    x_in = np.unique(np.concatenate([np.linspace(0.0, 10.0, int(n_points)), [5.0]]))
    area_in2 = np.asarray(nasa_cdv_area(x_in), dtype=float)

    def area_function_m2(x_m: float) -> float:
        return float(nasa_cdv_area(x_m / INCH_TO_M)) * INCH2_TO_M2

    return NozzleGeometry(
        x_m=x_in * INCH_TO_M,
        area_m2=area_in2 * INCH2_TO_M2,
        area_function=area_function_m2,
        name="NASA CDV verification nozzle",
    )

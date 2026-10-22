"""Reference nozzle geometries used by the project."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray


def nasa_cdv_area(x_in: ArrayLike) -> float | NDArray[np.float64]:
    """Return the NASA CDV reference nozzle cross-sectional area in in².

    Parameters
    ----------
    x_in:
        Axial coordinate in inches, in the inclusive range 0 <= x <= 10.

    Returns
    -------
    float or numpy.ndarray
        Cross-sectional area in square inches. A scalar input returns a float;
        an array-like input returns a NumPy array with the same shape.

    Notes
    -----
    This is the piecewise cosine area law published in the NASA NPARC
    Converging-Diverging Verification (CDV) Nozzle case. It is not a general
    nozzle design routine.
    """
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

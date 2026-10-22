"""Compressible-flow analysis utilities for converging-diverging nozzles."""

from .geometry import nasa_cdv_area
from .relations import (
    area_mach_relation,
    choked_mass_flow_rate,
    isentropic_ratios,
    mach_from_area_ratio,
    mass_flow_rate,
    normal_shock,
    static_properties,
)

__all__ = [
    "area_mach_relation",
    "choked_mass_flow_rate",
    "isentropic_ratios",
    "mach_from_area_ratio",
    "mass_flow_rate",
    "nasa_cdv_area",
    "normal_shock",
    "static_properties",
]

__version__ = "0.1.0"

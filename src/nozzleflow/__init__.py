"""Compressible-flow analysis utilities for converging-diverging nozzles.

The package currently provides analytical perfect-gas relations and reference
geometry. Back-pressure regime classification and CFD solvers are separate,
future milestones.
"""

from .relations import (
    choked_mass_flow_rate,
    isentropic_ratios,
    mach_from_area_ratio,
    mass_flow_rate,
    normal_shock,
    static_properties,
)

__all__ = [
    "choked_mass_flow_rate",
    "isentropic_ratios",
    "mach_from_area_ratio",
    "mass_flow_rate",
    "normal_shock",
    "static_properties",
]

__version__ = "0.1.0"

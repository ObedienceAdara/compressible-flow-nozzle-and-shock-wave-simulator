"""Compressible-flow utilities for converging-diverging nozzles."""
from .diagnostics import audit_solution
from .geometry import NozzleGeometry, nasa_cdv_area, nasa_cdv_geometry
from .models import GasModel, ReservoirState
from .regimes import FlowRegime, RegimeThresholds, classify_regime, compute_regime_thresholds
from .relations import (
    area_mach_relation, choked_mass_flow_rate, isentropic_ratios,
    mach_from_area_ratio, mach_from_pressure_ratio, mass_flow_rate,
    normal_shock, static_properties,
)
from .solution import NozzleSolution
from .solver import solve_nozzle

__all__ = [
    "audit_solution", "FlowRegime", "GasModel", "NozzleGeometry", "NozzleSolution", "RegimeThresholds",
    "ReservoirState", "area_mach_relation", "choked_mass_flow_rate", "classify_regime",
    "compute_regime_thresholds", "isentropic_ratios", "mach_from_area_ratio",
    "mach_from_pressure_ratio", "mass_flow_rate", "nasa_cdv_area",
    "nasa_cdv_geometry", "normal_shock", "solve_nozzle", "static_properties",
]
__version__ = "0.3.1"

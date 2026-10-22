"""Structured nozzle solution outputs and physical diagnostics."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import numpy as np
from numpy.typing import NDArray
from .regimes import FlowRegime, RegimeThresholds


@dataclass(frozen=True)
class NozzleSolution:
    """Axial flow profile with SI units.

    At a normal shock x_m contains the same shock coordinate twice, upstream
    state first and downstream state second, so exports and plots preserve the
    discontinuity.
    """
    x_m: NDArray[np.float64]
    area_m2: NDArray[np.float64]
    mach: NDArray[np.float64]
    pressure_pa: NDArray[np.float64]
    temperature_k: NDArray[np.float64]
    density_kg_m3: NDArray[np.float64]
    velocity_m_s: NDArray[np.float64]
    stagnation_pressure_pa: NDArray[np.float64]
    mass_flow_rate_kg_s: float
    back_pressure_pa: float
    regime: FlowRegime
    thresholds: RegimeThresholds
    shock_position_m: float | None = None
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        fields=("x_m","area_m2","mach","pressure_pa","temperature_k","density_kg_m3",
                "velocity_m_s","stagnation_pressure_pa")
        arrays={}
        sizes=set()
        for name in fields:
            values=np.asarray(getattr(self,name),dtype=float).copy()
            if values.ndim!=1 or values.size<2:
                raise ValueError(f"{name} must be a 1-D profile with >= 2 points.")
            if not np.all(np.isfinite(values)):
                raise ValueError(f"{name} must contain finite values.")
            if name=="mach" and np.any(values<0.0):
                raise ValueError("Mach numbers cannot be negative.")
            elif name=="velocity_m_s" and np.any(values<0.0):
                raise ValueError("Velocity cannot be negative for this model.")
            elif name not in ("x_m","mach","velocity_m_s") and np.any(values<=0.0):
                raise ValueError(f"{name} must contain positive values.")
            sizes.add(values.size)
            values.setflags(write=False)
            arrays[name]=values
        if len(sizes)!=1:
            raise ValueError("All profile arrays must have the same length.")
        if np.any(np.diff(arrays["x_m"])<0.0):
            raise ValueError("x_m must be increasing; duplicates are permitted at shocks.")
        if not np.isfinite(self.mass_flow_rate_kg_s) or self.mass_flow_rate_kg_s<0.0:
            raise ValueError("mass_flow_rate_kg_s must be finite and non-negative.")
        if not np.isfinite(self.back_pressure_pa) or self.back_pressure_pa<=0.0:
            raise ValueError("back_pressure_pa must be positive and finite.")
        if self.shock_position_m is not None and not np.isfinite(self.shock_position_m):
            raise ValueError("shock_position_m must be finite when supplied.")
        for name,values in arrays.items():
            object.__setattr__(self,name,values)

    @property
    def exit_pressure_pa(self)->float:
        """Exit static pressure; downstream value if shock is at the exit."""
        return float(self.pressure_pa[-1])

    @property
    def exit_mach(self)->float:
        """Exit Mach; downstream value if a shock is at the exit."""
        return float(self.mach[-1])

    @property
    def mass_flow_relative_spread(self)->float:
        """Maximum relative deviation of rho V A from reported mass flow."""
        local=self.density_kg_m3*self.velocity_m_s*self.area_m2
        if self.mass_flow_rate_kg_s==0.0:
            return float(np.max(np.abs(local)))
        return float(np.max(np.abs(local-self.mass_flow_rate_kg_s))/self.mass_flow_rate_kg_s)

    def summary(self)->dict[str,Any]:
        """Return JSON-serializable scalar metadata and diagnostics."""
        return {
            "regime":self.regime.value,
            "back_pressure_pa":self.back_pressure_pa,
            "back_pressure_over_total":self.back_pressure_pa/float(self.stagnation_pressure_pa[0]),
            "exit_pressure_pa":self.exit_pressure_pa,
            "exit_pressure_over_back_pressure":self.exit_pressure_pa/self.back_pressure_pa,
            "exit_mach":self.exit_mach,
            "mass_flow_rate_kg_s":self.mass_flow_rate_kg_s,
            "shock_position_m":self.shock_position_m,
            "choking_back_pressure_ratio":self.thresholds.choking_back_pressure_ratio,
            "shock_at_exit_back_pressure_ratio":self.thresholds.shock_at_exit_back_pressure_ratio,
            "isentropic_supersonic_exit_pressure_ratio":self.thresholds.isentropic_supersonic_exit_pressure_ratio,
            "mass_flow_relative_spread":self.mass_flow_relative_spread,
            "notes":list(self.notes),
        }

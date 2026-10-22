"""Validated input and data models for nozzle-flow calculations."""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class GasModel:
    """Calorically perfect gas properties."""

    gamma: float = 1.4
    gas_constant: float = 287.05
    name: str = "Air (calorically perfect)"

    def __post_init__(self) -> None:
        if not math.isfinite(self.gamma) or self.gamma <= 1.0:
            raise ValueError("gamma must be finite and greater than one.")
        if not math.isfinite(self.gas_constant) or self.gas_constant <= 0.0:
            raise ValueError("gas_constant must be positive and finite.")
        if not self.name.strip():
            raise ValueError("name must not be empty.")


@dataclass(frozen=True)
class ReservoirState:
    """Uniform reservoir stagnation conditions in SI units."""

    total_pressure_pa: float
    total_temperature_k: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.total_pressure_pa) or self.total_pressure_pa <= 0.0:
            raise ValueError("total_pressure_pa must be positive and finite.")
        if not math.isfinite(self.total_temperature_k) or self.total_temperature_k <= 0.0:
            raise ValueError("total_temperature_k must be positive and finite.")

"""Critical pressure ratios and transparent flow-regime classification."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math

from .geometry import NozzleGeometry
from .models import GasModel, ReservoirState
from .relations import isentropic_ratios, mach_from_area_ratio, normal_shock


class FlowRegime(str, Enum):
    """Ideal quasi-one-dimensional nozzle flow categories."""

    NO_FLOW = "no_flow"
    UNCHOKED_SUBSONIC = "unchoked_subsonic"
    CHOKED_TRANSITION = "choked_transition"
    INTERNAL_NORMAL_SHOCK = "internal_normal_shock"
    NORMAL_SHOCK_AT_EXIT = "normal_shock_at_exit"
    SUPERSONIC_OVEREXPANDED = "supersonic_overexpanded"
    SUPERSONIC_MATCHED = "supersonic_matched"
    SUPERSONIC_UNDEREXPANDED = "supersonic_underexpanded"


@dataclass(frozen=True)
class RegimeThresholds:
    """Dimensionless back-pressure thresholds for one nozzle and gas model."""

    exit_area_to_throat: float
    choking_back_pressure_ratio: float
    shock_at_exit_back_pressure_ratio: float
    isentropic_supersonic_exit_pressure_ratio: float
    subsonic_exit_mach_at_choking: float
    supersonic_exit_mach: float

    def __post_init__(self) -> None:
        values = (
            self.exit_area_to_throat, self.choking_back_pressure_ratio,
            self.shock_at_exit_back_pressure_ratio,
            self.isentropic_supersonic_exit_pressure_ratio,
            self.subsonic_exit_mach_at_choking, self.supersonic_exit_mach,
        )
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Regime threshold values must all be finite.")
        if self.exit_area_to_throat <= 1.0:
            raise ValueError("A converging-diverging nozzle with Ae/At > 1 is required.")
        if not (
            self.choking_back_pressure_ratio
            > self.shock_at_exit_back_pressure_ratio
            > self.isentropic_supersonic_exit_pressure_ratio
            > 0.0
        ):
            raise ValueError("Ideal-nozzle pressure thresholds are not ordered physically.")


def compute_regime_thresholds(
    geometry: NozzleGeometry,
    gas: GasModel = GasModel(),
) -> RegimeThresholds:
    """Compute choking-onset, shock-at-exit, and design-exit pressure ratios.

    Choking onset uses the subsonic exit solution with a sonic throat. The
    shock-at-exit value applies a normal-shock jump to the isentropic
    supersonic exit state. The design value is the isentropic supersonic exit
    static pressure. All ratios are relative to upstream reservoir total pressure.
    """
    area_ratio = geometry.exit_area_m2 / geometry.throat_area_m2
    if area_ratio <= 1.0 + 1e-12:
        raise ValueError("A converging-diverging nozzle with Ae/At > 1 is required.")
    m_sub = mach_from_area_ratio(area_ratio, "subsonic", gas.gamma)
    m_sup = mach_from_area_ratio(area_ratio, "supersonic", gas.gamma)
    p_sub = isentropic_ratios(m_sub, gas.gamma)["pressure_ratio"]
    p_sup = isentropic_ratios(m_sup, gas.gamma)["pressure_ratio"]
    p_shock_exit = p_sup * normal_shock(m_sup, gas.gamma)["pressure_ratio"]
    return RegimeThresholds(
        exit_area_to_throat=area_ratio,
        choking_back_pressure_ratio=p_sub,
        shock_at_exit_back_pressure_ratio=p_shock_exit,
        isentropic_supersonic_exit_pressure_ratio=p_sup,
        subsonic_exit_mach_at_choking=m_sub,
        supersonic_exit_mach=m_sup,
    )


def classify_regime(
    back_pressure_pa: float,
    reservoir: ReservoirState,
    thresholds: RegimeThresholds,
    boundary_tolerance: float = 1e-8,
) -> FlowRegime:
    """Classify a back pressure relative to reservoir total pressure.

    A back pressure equal to total pressure is the zero-through-flow limit.
    Back pressure greater than reservoir total pressure is rejected. Threshold
    equalities are handled explicitly to give deterministic boundary labels.
    """
    pb = float(back_pressure_pa)
    tolerance = float(boundary_tolerance)
    if not math.isfinite(pb) or pb <= 0.0:
        raise ValueError("back_pressure_pa must be positive and finite.")
    if not math.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError("boundary_tolerance must be finite and non-negative.")
    ratio = pb / reservoir.total_pressure_pa
    if ratio > 1.0 + tolerance:
        raise ValueError("Back pressure exceeds reservoir total pressure; no forward-flow solution.")
    if math.isclose(ratio, 1.0, rel_tol=0.0, abs_tol=tolerance):
        return FlowRegime.NO_FLOW

    cp = thresholds.choking_back_pressure_ratio
    sp = thresholds.shock_at_exit_back_pressure_ratio
    ep = thresholds.isentropic_supersonic_exit_pressure_ratio
    close = lambda a, b: math.isclose(a, b, rel_tol=0.0, abs_tol=tolerance)

    if ratio > cp and not close(ratio, cp):
        return FlowRegime.UNCHOKED_SUBSONIC
    if close(ratio, cp):
        return FlowRegime.CHOKED_TRANSITION
    if ratio > sp and not close(ratio, sp):
        return FlowRegime.INTERNAL_NORMAL_SHOCK
    if close(ratio, sp):
        return FlowRegime.NORMAL_SHOCK_AT_EXIT
    if ratio > ep and not close(ratio, ep):
        return FlowRegime.SUPERSONIC_OVEREXPANDED
    if close(ratio, ep):
        return FlowRegime.SUPERSONIC_MATCHED
    return FlowRegime.SUPERSONIC_UNDEREXPANDED

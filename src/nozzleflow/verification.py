"""Quantitative comparison of solver profiles with analytical references."""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
from .reference_data import ReferenceDistribution
from .solution import NozzleSolution


@dataclass(frozen=True)
class ErrorMetrics:
    """Pointwise reference errors; all values use the units of the quantity."""
    quantity: str
    n_points: int
    n_excluded_at_discontinuity: int
    rmse: float
    mean_error: float
    max_absolute_error: float
    normalized_rmse: float
    source_url: str

    def as_dict(self)->dict[str,object]:
        return {
            "quantity":self.quantity,"n_points":self.n_points,
            "n_excluded_at_discontinuity":self.n_excluded_at_discontinuity,
            "rmse":self.rmse,"mean_error":self.mean_error,
            "max_absolute_error":self.max_absolute_error,
            "normalized_rmse":self.normalized_rmse,"source_url":self.source_url,
        }


def compare_to_reference(
    solution: NozzleSolution,
    reference: ReferenceDistribution,
    shock_coordinate_tolerance_m: float = 1e-12,
) -> ErrorMetrics:
    """Compute error metrics without interpolating across a duplicated shock.

    Mach references compare against solution.mach. Pressure references compare
    against static pressure in Pa. If a solution contains a shock, reference
    stations on each side are interpolated only against that side; points
    exactly at the computed discontinuity are excluded and counted.
    """
    tol=float(shock_coordinate_tolerance_m)
    if not math.isfinite(tol) or tol<0.0:
        raise ValueError("shock_coordinate_tolerance_m must be non-negative and finite.")
    if reference.x_m[0] < solution.x_m[0]-tol or reference.x_m[-1] > solution.x_m[-1]+tol:
        raise ValueError("Reference stations extend outside the solver profile domain.")
    values=solution.mach if reference.quantity=="mach" else solution.pressure_pa
    jumps=np.flatnonzero(np.diff(solution.x_m)==0.0)
    excluded=0
    if jumps.size:
        if jumps.size!=1:
            raise ValueError("Comparison currently supports one normal-shock discontinuity.")
        j=int(jumps[0]);xs=float(solution.x_m[j])
        left=reference.x_m < xs-tol
        right=reference.x_m > xs+tol
        at=np.abs(reference.x_m-xs)<=tol
        excluded=int(np.count_nonzero(at))
        pred=np.empty_like(reference.values)
        if np.any(left):
            pred[left]=np.interp(reference.x_m[left],solution.x_m[:j+1],values[:j+1])
        if np.any(right):
            pred[right]=np.interp(reference.x_m[right],solution.x_m[j+1:],values[j+1:])
        mask=~at
    else:
        pred=np.interp(reference.x_m,solution.x_m,values)
        mask=np.ones(reference.x_m.size,dtype=bool)
    truth=reference.values[mask]
    error=pred[mask]-truth
    if error.size==0:
        raise ValueError("No reference points remain after excluding shock-coordinate points.")
    rmse=float(np.sqrt(np.mean(error**2)))
    scale=float(np.max(np.abs(truth)))
    return ErrorMetrics(
        quantity=reference.quantity,n_points=int(error.size),
        n_excluded_at_discontinuity=excluded,rmse=rmse,
        mean_error=float(np.mean(error)),
        max_absolute_error=float(np.max(np.abs(error))),
        normalized_rmse=rmse/scale if scale>0.0 else math.nan,
        source_url=reference.source_url,
    )

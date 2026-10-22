"""Small reproducible export helpers for nozzle profiles."""
from __future__ import annotations
import csv
import json
from pathlib import Path
from typing import Any
from .diagnostics import audit_solution
from .solution import NozzleSolution


PROFILE_COLUMNS=(
    ("x_m","x_m"),("area_m2","area_m2"),("mach","mach"),
    ("pressure_pa","pressure_pa"),("temperature_k","temperature_k"),
    ("density_kg_m3","density_kg_m3"),("velocity_m_s","velocity_m_s"),
    ("stagnation_pressure_pa","stagnation_pressure_pa"),
)


def write_profile_csv(solution: NozzleSolution, path: str | Path) -> Path:
    """Write the axial solution table in SI units, preserving duplicate shock rows."""
    target=Path(path)
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.writer(stream)
        writer.writerow([column for column,_ in PROFILE_COLUMNS])
        for i in range(solution.x_m.size):
            writer.writerow([format(float(getattr(solution,field)[i]),".16g")
                for _,field in PROFILE_COLUMNS])
    return target


def write_summary_json(
    solution: NozzleSolution,
    path: str | Path,
    include_audit: bool = True,
    indent: int = 2,
) -> Path:
    """Write solver metadata and diagnostics as JSON."""
    target=Path(path)
    target.parent.mkdir(parents=True,exist_ok=True)
    payload:dict[str,Any]=solution.summary()
    if include_audit:
        payload["audit"]=audit_solution(solution)
    target.write_text(json.dumps(payload,indent=indent,allow_nan=False)+"\n",encoding="utf-8")
    return target

import csv
import json
import numpy as np

from nozzleflow import ReservoirState, nasa_cdv_geometry, solve_nozzle
from nozzleflow.io import write_profile_csv, write_summary_json


def test_profile_csv_has_si_headers_and_preserves_duplicate_shock_rows(tmp_path):
    geometry=nasa_cdv_geometry(101)
    reservoir=ReservoirState(6894.757293168,100.0*5.0/9.0)
    sol=solve_nozzle(geometry,reservoir,0.75*reservoir.total_pressure_pa)
    path=write_profile_csv(sol,tmp_path/"nested"/"profile.csv")
    with path.open(newline="",encoding="utf-8") as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==sol.x_m.size
    assert list(rows[0])==[
        "x_m","area_m2","mach","pressure_pa","temperature_k",
        "density_kg_m3","velocity_m_s","stagnation_pressure_pa"
    ]
    duplicate=np.flatnonzero(np.diff(sol.x_m)==0.0)[0]
    assert float(rows[duplicate+1]["x_m"])==float(rows[duplicate+2]["x_m"])
    assert float(rows[duplicate+1]["mach"])>1.0
    assert float(rows[duplicate+2]["mach"])<1.0


def test_summary_json_is_valid_and_contains_audit(tmp_path):
    geometry=nasa_cdv_geometry(101)
    reservoir=ReservoirState(200_000.0,300.0)
    sol=solve_nozzle(geometry,reservoir,0.89*reservoir.total_pressure_pa)
    path=write_summary_json(sol,tmp_path/"summary.json")
    content=json.loads(path.read_text(encoding="utf-8"))
    assert content["regime"]=="unchoked_subsonic"
    assert "audit" in content
    assert content["audit"]["passed"] is True

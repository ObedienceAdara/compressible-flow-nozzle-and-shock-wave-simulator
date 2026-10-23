"""Regression checks for the version-controlled numerical evidence.

These tests protect the checked-in baseline snapshots as data, not only the
solver implementation. Updating them is an intentional scientific-record change.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "results" / "v0.3.0"


def _read_json(name: str):
    with (RESULTS / name).open(encoding="utf-8") as stream:
        return json.load(stream)


def _read_csv(name: str):
    with (RESULTS / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_critical_threshold_snapshot_is_finite_and_physically_ordered():
    values = _read_json("critical_thresholds.json")
    assert values["baseline_source_revision"] == "f87b539d52ec4583b550b97baf70f5d6a9de5e69"
    choking = values["choking_back_pressure_ratio"]
    shock_exit = values["shock_at_exit_back_pressure_ratio"]
    design = values["isentropic_supersonic_exit_pressure_ratio"]
    assert math.isfinite(choking) and math.isfinite(shock_exit) and math.isfinite(design)
    assert 1.0 > choking > shock_exit > design > 0.0
    assert values["exit_area_to_throat_area"] == 1.5


def test_representative_snapshot_covers_all_expected_regime_families():
    rows = _read_csv("representative_cases.csv")
    assert len(rows) == 12
    names = {row["case_name"] for row in rows}
    assert {
        "zero-flow", "nasa-p89", "choking-onset", "nasa-p75",
        "shock-at-exit", "supersonic-design", "nasa-p16-rounded",
    } <= names
    assert all(row["audit_passed"].lower() == "true" for row in rows)

    by_name = {row["case_name"]: row for row in rows}
    assert by_name["nasa-p75"]["regime"] == "internal_normal_shock"
    assert float(by_name["nasa-p75"]["shock_position_in"]) == pytest.approx(7.5622864, abs=2e-5)
    assert float(by_name["supersonic-design"]["exit_pressure_over_p0"]) == pytest.approx(
        float(by_name["supersonic-design"]["back_pressure_ratio"]), rel=1e-12
    )


def test_sweep_snapshot_has_62_finite_sorted_and_audited_states():
    rows = _read_csv("back_pressure_sweep.csv")
    assert len(rows) == 62
    ratios = [float(row["back_pressure_ratio"]) for row in rows]
    assert all(math.isfinite(value) for value in ratios)
    assert ratios == sorted(ratios)
    assert len(set(ratios)) == len(ratios)
    assert all(row["audit_passed"].lower() == "true" for row in rows)


def test_shock_curve_has_100_points_and_monotonic_pressure_response():
    rows = _read_csv("shock_position_curve.csv")
    assert len(rows) == 100
    x = [float(row["shock_position_in"]) for row in rows]
    ratio = [float(row["back_pressure_ratio"]) for row in rows]
    assert all(a < b for a, b in zip(x, x[1:]))
    assert all(a > b for a, b in zip(ratio, ratio[1:]))
    limits = _read_json("critical_thresholds.json")
    assert ratio[0] == pytest.approx(limits["choking_back_pressure_ratio"], abs=2e-5)
    assert ratio[-1] == pytest.approx(limits["shock_at_exit_back_pressure_ratio"], abs=2e-5)


def test_reference_metrics_snapshot_has_six_sources_and_no_errors():
    payload = _read_json("reference_comparison_metrics.json")
    assert payload["is_experimental_validation"] is False
    assert payload["errors"] == {}
    comparisons = payload["comparisons"]
    assert set(comparisons) == {"p89", "p75", "p16"}
    expected_rmse = {
        ("p89", "pressure_p89"): 0.003076767686497185,
        ("p89", "mach_p89"): 6.737527790151116e-7,
        ("p75", "pressure_p75"): 0.3829274715352379,
        ("p75", "mach_p75"): 4.3469547053242495e-5,
        ("p16", "pressure_p16"): 0.3524184584155998,
        ("p16", "mach_p16"): 3.224061919758511e-5,
    }
    for case_name, metrics in comparisons.items():
        for metric_name, metric in metrics.items():
            assert metric["rmse"] == pytest.approx(
                expected_rmse[(case_name, metric_name)], rel=1e-12
            )
    for case in comparisons.values():
        assert set(case) == {
            next(key for key in case if key.startswith("pressure_")),
            next(key for key in case if key.startswith("mach_")),
        }
        for metric in case.values():
            assert metric["n_points"] == 51
            assert metric["n_excluded_at_discontinuity"] == 0
            assert math.isfinite(metric["rmse"])
            assert math.isfinite(metric["max_absolute_error"])
            assert metric["rmse"] >= 0.0
            assert metric["max_absolute_error"] >= metric["rmse"]



def test_standalone_snapshot_validator_succeeds():
    import subprocess
    import sys

    completed = subprocess.run(
        [sys.executable, str(ROOT / "examples" / "verify_release_snapshot.py")],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert "Snapshot validation successful: 6 groups checked." in completed.stdout

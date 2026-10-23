#!/usr/bin/env python3
"""Validate checked-in baseline result files without requiring pytest or plotting.

This script validates the structure and selected physical invariants of the
version-controlled result snapshot. It does not rerun the solver or refetch NASA
data; use run_full_suite.py for a fresh calculation and reference comparison.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "results" / "v0.3.0"


class SnapshotValidationError(RuntimeError):
    """Raised when committed release evidence does not meet its invariants."""


def read_json(name: str) -> dict[str, Any]:
    path = RESULTS / name
    if not path.is_file():
        raise SnapshotValidationError(f"Missing required JSON file: {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise SnapshotValidationError(f"Expected a JSON object in {path.name}")
    return value


def read_csv(name: str) -> list[dict[str, str]]:
    path = RESULTS / name
    if not path.is_file():
        raise SnapshotValidationError(f"Missing required CSV file: {path.relative_to(ROOT)}")
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise SnapshotValidationError(f"No data rows in {path.name}")
    return rows


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SnapshotValidationError(message)


def finite_number(value: Any, label: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise SnapshotValidationError(f"{label} is not numeric: {value!r}") from exc
    require(math.isfinite(result), f"{label} is not finite: {value!r}")
    return result


def validate() -> list[str]:
    passed: list[str] = []
    thresholds = read_json("critical_thresholds.json")
    require(
        thresholds.get("baseline_source_revision")
        == "f87b539d52ec4583b550b97baf70f5d6a9de5e69",
        "Critical-threshold snapshot source revision is unexpected.",
    )
    choking = finite_number(thresholds["choking_back_pressure_ratio"], "choking ratio")
    shock_exit = finite_number(thresholds["shock_at_exit_back_pressure_ratio"], "shock-at-exit ratio")
    design = finite_number(
        thresholds["isentropic_supersonic_exit_pressure_ratio"], "design exit ratio"
    )
    require(1.0 > choking > shock_exit > design > 0.0, "Critical ratios are not physically ordered.")
    require(
        math.isclose(float(thresholds["exit_area_to_throat_area"]), 1.5, rel_tol=0.0, abs_tol=1e-12),
        "Baseline geometry is not Ae/At = 1.5.",
    )
    passed.append("critical thresholds")

    cases = read_csv("representative_cases.csv")
    require(len(cases) == 12, f"Expected 12 representative rows, got {len(cases)}.")
    require(
        all(row["audit_passed"].strip().lower() == "true" for row in cases),
        "At least one representative case is marked as failed.",
    )
    by_name = {row["case_name"]: row for row in cases}
    required_cases = {
        "zero-flow", "nasa-p89", "choking-onset", "nasa-p75",
        "shock-at-exit", "supersonic-design", "nasa-p16-rounded",
    }
    require(required_cases.issubset(by_name), "One or more expected representative cases are missing.")
    p75 = by_name["nasa-p75"]
    require(p75["regime"] == "internal_normal_shock", "NASA p75 must contain an internal shock.")
    require(
        math.isclose(
            finite_number(p75["shock_position_in"], "NASA p75 shock position"),
            7.5622864008,
            rel_tol=0.0,
            abs_tol=2e-5,
        ),
        "NASA p75 shock position differs from its recorded baseline.",
    )
    mdot = finite_number(p75["mass_flow_rate_kg_s"], "NASA p75 mass flow")
    require(math.isclose(mdot, 0.0241192707545, rel_tol=1e-10), "NASA p75 mass flow changed.")
    passed.append("representative cases")

    sweep = read_csv("back_pressure_sweep.csv")
    require(len(sweep) == 62, f"Expected 62 sweep rows, got {len(sweep)}.")
    ratios = [finite_number(row["back_pressure_ratio"], "sweep pressure ratio") for row in sweep]
    require(ratios == sorted(ratios), "Sweep pressure ratios are not in ascending order.")
    require(len(set(ratios)) == len(ratios), "Sweep pressure ratios contain duplicates.")
    require(
        all(row["audit_passed"].strip().lower() == "true" for row in sweep),
        "At least one sweep case is marked as failed.",
    )
    passed.append("back-pressure sweep")

    shock_curve = read_csv("shock_position_curve.csv")
    require(len(shock_curve) == 100, f"Expected 100 shock-curve rows, got {len(shock_curve)}.")
    xs = [finite_number(row["shock_position_in"], "shock-curve coordinate") for row in shock_curve]
    pbs = [finite_number(row["back_pressure_ratio"], "shock-curve pressure ratio") for row in shock_curve]
    require(all(left < right for left, right in zip(xs, xs[1:])), "Shock coordinates must increase.")
    require(all(left > right for left, right in zip(pbs, pbs[1:])), "Shock back pressure must fall downstream.")
    require(math.isclose(pbs[0], choking, rel_tol=0.0, abs_tol=2e-5), "Shock-curve upstream limit disagrees.")
    require(math.isclose(pbs[-1], shock_exit, rel_tol=0.0, abs_tol=2e-5), "Shock-curve exit limit disagrees.")
    passed.append("shock-position curve")

    metrics = read_json("reference_comparison_metrics.json")
    require(metrics.get("is_experimental_validation") is False, "Reference data must not be labelled experimental.")
    require(metrics.get("errors") == {}, "Reference snapshot records retrieval or parsing errors.")
    comparisons = metrics.get("comparisons", {})
    require(set(comparisons) == {"p89", "p75", "p16"}, "Expected NASA cases p89, p75 and p16.")
    metric_count = 0
    for case_name, by_quantity in comparisons.items():
        require(len(by_quantity) == 2, f"{case_name} must contain pressure and Mach metrics.")
        for quantity, metric in by_quantity.items():
            require(metric.get("n_points") == 51, f"Unexpected point count for {case_name}/{quantity}.")
            require(metric.get("n_excluded_at_discontinuity") == 0, f"Unexpected excluded points for {case_name}/{quantity}.")
            rmse = finite_number(metric["rmse"], f"{case_name}/{quantity} RMSE")
            max_error = finite_number(metric["max_absolute_error"], f"{case_name}/{quantity} max error")
            finite_number(metric["normalized_rmse"], f"{case_name}/{quantity} normalized RMSE")
            require(0.0 <= rmse <= max_error, f"Invalid error metrics for {case_name}/{quantity}.")
            require(str(metric.get("source_url", "")).startswith("https://"), "Reference source URL is missing.")
            metric_count += 1
    require(metric_count == 6, f"Expected six reference metrics, got {metric_count}.")
    passed.append("NASA analytical-reference metrics")

    manifest = read_json("run_manifest.json")
    require(
        manifest.get("source_revision") == "f87b539d52ec4583b550b97baf70f5d6a9de5e69",
        "Historical manifest source revision is unexpected.",
    )
    counts = manifest.get("run_counts", {})
    require(counts.get("representative_cases") == 12, "Manifest representative count mismatch.")
    require(counts.get("back_pressure_sweep_points") == 62, "Manifest sweep count mismatch.")
    require(counts.get("shock_position_samples") == 100, "Manifest shock-curve count mismatch.")
    require(counts.get("representative_audit_failures") == 0, "Manifest reports representative failures.")
    require(counts.get("sweep_audit_failures") == 0, "Manifest reports sweep failures.")
    passed.append("source and environment manifest")
    return passed


def main() -> int:
    try:
        passed = validate()
    except (SnapshotValidationError, OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    for check in passed:
        print(f"PASS: {check}")
    print(f"Snapshot validation successful: {len(passed)} groups checked.")
    print("Note: this validates persisted evidence; it does not rerun the solver or NASA comparisons.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

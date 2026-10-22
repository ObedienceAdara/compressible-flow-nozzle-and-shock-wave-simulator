"""Run an end-to-end nozzle study and generate reproducible figures/data.

Run with:
    python -m pip install -e ".[dev,plot]"
    python examples/run_full_suite.py --output-dir outputs/full-run

Outputs include representative regimes, a back-pressure sweep, thresholds,
shock-position curve, plots, shock-motion GIF, CSV/JSON data and optional
NASA-reference comparisons.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import platform
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
import scipy

from nozzleflow import GasModel, ReservoirState, audit_solution, nasa_cdv_geometry, solve_nozzle
from nozzleflow.io import write_profile_csv
from nozzleflow.plotting import plot_solution
from nozzleflow.regimes import compute_regime_thresholds
from nozzleflow.shock import back_pressure_ratio_for_shock_position
from nozzleflow.reference_data import load_nasa_cdv_distribution
from nozzleflow.verification import compare_to_reference

NASA_P0_PA = 6894.757293168
NASA_T0_K = 100.0 * 5.0 / 9.0
IN_TO_M = 0.0254


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import csv
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def save_threshold_plot(output: Path, thresholds: object) -> None:
    choking = float(thresholds.choking_back_pressure_ratio)
    shock_exit = float(thresholds.shock_at_exit_back_pressure_ratio)
    design = float(thresholds.isentropic_supersonic_exit_pressure_ratio)
    fig, ax = plt.subplots(figsize=(12, 3.8), constrained_layout=True)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-0.8, 1.0)
    ax.set_yticks([])
    ax.set_xlabel("Back pressure / reservoir total pressure, pb / p0")
    ax.set_title("Ideal CD nozzle: calculated back-pressure regime boundaries")
    ax.axvline(choking, linestyle="--", linewidth=1.5, label=f"Choking onset: {choking:.6f}")
    ax.axvline(shock_exit, linestyle="--", linewidth=1.5, label=f"Normal shock at exit: {shock_exit:.6f}")
    ax.axvline(design, linestyle="--", linewidth=1.5, label=f"Shock-free design exit: {design:.6f}")
    spans = [
        (choking, 1.0, "Unchoked subsonic"),
        (shock_exit, choking, "Internal normal shock"),
        (design, shock_exit, "Supersonic interior: overexpanded"),
        (0.0, design, "Underexpanded"),
    ]
    for left, right, label in spans:
        ax.annotate(label, ((left + right) / 2.0, 0.38), ha="center", va="center", fontsize=9)
    ax.legend(loc="lower center", ncol=3, fontsize=8)
    ax.grid(axis="x", alpha=0.25)
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_sweep(output: Path, sweep_rows: list[dict[str, object]]) -> None:
    ratios = np.array([float(row["back_pressure_ratio"]) for row in sweep_rows])
    mdot = np.array([float(row["mass_flow_rate_kg_s"]) for row in sweep_rows])
    regime = [str(row["regime"]) for row in sweep_rows]
    shock_in = np.array([
        np.nan if row["shock_position_in"] in ("", None) else float(row["shock_position_in"])
        for row in sweep_rows
    ])
    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    ax.plot(ratios, mdot, marker=".", markersize=3, linewidth=1.2)
    ax.set_xlabel("Back pressure / reservoir total pressure, pb / p0")
    ax.set_ylabel("Mass flow rate (kg/s)")
    ax.set_title("Mass-flow response to downstream back pressure")
    ax.grid(True, alpha=0.3)
    fig.savefig(output / "mass_flow_vs_back_pressure.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    valid = np.isfinite(shock_in)
    if np.any(valid):
        ax.plot(ratios[valid], shock_in[valid], marker="o", markersize=3, linewidth=1.2)
    ax.set_xlabel("Back pressure / reservoir total pressure, pb / p0")
    ax.set_ylabel("Internal normal-shock position (in)")
    ax.set_title("Computed shock position as back pressure changes")
    ax.grid(True, alpha=0.3)
    fig.savefig(output / "shock_position_vs_back_pressure.png", dpi=180)
    plt.close(fig)

    labels = sorted(set(regime))
    counts = [regime.count(label) for label in labels]
    fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)
    ax.bar(labels, counts)
    ax.set_xlabel("Classified flow regime")
    ax.set_ylabel("Sweep samples")
    ax.set_title("Regime classifications across the back-pressure sweep")
    ax.tick_params(axis="x", labelrotation=35)
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(output / "regime_sample_counts.png", dpi=180)
    plt.close(fig)


def save_overlay_plot(output: Path, label: str, solution: object, references: dict[str, object], p0: float) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    axes[0].plot(solution.x_m / IN_TO_M, solution.mach, label="Computed")
    axes[0].set_xlabel("Axial coordinate (in)")
    axes[0].set_ylabel("Mach number")
    axes[0].set_title(f"{label}: Mach")
    axes[0].grid(True, alpha=0.3)
    axes[1].plot(solution.x_m / IN_TO_M, solution.pressure_pa / p0, label="Computed")
    axes[1].set_xlabel("Axial coordinate (in)")
    axes[1].set_ylabel("Static pressure / p0")
    axes[1].set_title(f"{label}: pressure")
    axes[1].grid(True, alpha=0.3)
    for ref in references.values():
        x_in = ref.x_m / IN_TO_M
        if ref.quantity == "mach":
            axes[0].plot(x_in, ref.values, marker=".", markersize=3, linewidth=0.8, label="NASA analytic reference")
        elif ref.quantity == "pressure_pa":
            axes[1].plot(x_in, ref.values / p0, marker=".", markersize=3, linewidth=0.8, label="NASA analytic reference")
    axes[0].legend(fontsize=8)
    axes[1].legend(fontsize=8)
    fig.suptitle("Computed profile against NASA analytical distribution")
    fig.savefig(output, dpi=180)
    plt.close(fig)


def generate_shock_animation(output: Path, geometry: object, reservoir: object, gas: object, thresholds: object) -> dict[str, object]:
    low = float(thresholds.shock_at_exit_back_pressure_ratio)
    high = float(thresholds.choking_back_pressure_ratio)
    ratios = np.linspace(low + 0.006, high - 0.006, 18)
    frames = []
    for ratio in ratios:
        result = solve_nozzle(geometry, reservoir, float(ratio * reservoir.total_pressure_pa), gas)
        if result.shock_position_m is not None:
            frames.append((float(ratio), result))
    if len(frames) < 3:
        raise RuntimeError("Not enough internal-shock frames were generated.")

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), constrained_layout=True)
    x0 = frames[0][1].x_m / IN_TO_M
    line_mach, = axes[0].plot(x0, frames[0][1].mach, linewidth=1.8)
    line_pressure, = axes[1].plot(x0, frames[0][1].pressure_pa / reservoir.total_pressure_pa, linewidth=1.8)
    shock_lines = [
        axes[0].axvline(frames[0][1].shock_position_m / IN_TO_M, linestyle="--"),
        axes[1].axvline(frames[0][1].shock_position_m / IN_TO_M, linestyle="--"),
    ]
    axes[0].set(xlabel="Axial coordinate (in)", ylabel="Mach number", title="Mach profile")
    axes[1].set(xlabel="Axial coordinate (in)", ylabel="Static pressure / p0", title="Pressure profile")
    for ax in axes:
        ax.grid(True, alpha=0.25)
    title = fig.suptitle("Normal shock moving as back pressure changes")

    def update(index: int):
        ratio, result = frames[index]
        x = result.x_m / IN_TO_M
        line_mach.set_data(x, result.mach)
        line_pressure.set_data(x, result.pressure_pa / reservoir.total_pressure_pa)
        xs = result.shock_position_m / IN_TO_M
        for marker in shock_lines:
            marker.set_xdata([xs, xs])
        title.set_text(f"Normal shock: x = {xs:.4f} in; pb/p0 = {ratio:.5f}")
        return line_mach, line_pressure, *shock_lines, title

    animation = FuncAnimation(fig, update, frames=len(frames), interval=250, blit=False)
    animation.save(output, writer=PillowWriter(fps=4), dpi=110)
    plt.close(fig)
    return {
        "file": output.name,
        "frames": len(frames),
        "back_pressure_ratio_min": float(min(item[0] for item in frames)),
        "back_pressure_ratio_max": float(max(item[0] for item in frames)),
        "shock_position_in_min": float(min(item[1].shock_position_m for item in frames) / IN_TO_M),
        "shock_position_in_max": float(max(item[1].shock_position_m for item in frames) / IN_TO_M),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate full nozzle simulation outputs.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/full-run"))
    parser.add_argument("--points", type=int, default=301)
    parser.add_argument("--skip-reference-download", action="store_true")
    args = parser.parse_args()
    if args.points < 21:
        parser.error("--points must be >= 21.")

    output = args.output_dir
    cases_dir, figures_dir = output / "cases", output / "figures"
    data_dir, ref_dir = output / "data", output / "data" / "nasa-reference"
    for path in (cases_dir, figures_dir, data_dir, ref_dir):
        path.mkdir(parents=True, exist_ok=True)

    geometry = nasa_cdv_geometry(args.points)
    gas = GasModel()
    reservoir = ReservoirState(NASA_P0_PA, NASA_T0_K)
    thresholds = compute_regime_thresholds(geometry, gas)
    write_json(data_dir / "critical_thresholds.json", {
        "geometry": geometry.name,
        "gamma": gas.gamma,
        "gas_constant_j_kg_k": gas.gas_constant,
        "reservoir_total_pressure_pa": reservoir.total_pressure_pa,
        "reservoir_total_temperature_k": reservoir.total_temperature_k,
        "exit_area_to_throat_area": thresholds.exit_area_to_throat,
        "choking_back_pressure_ratio": thresholds.choking_back_pressure_ratio,
        "shock_at_exit_back_pressure_ratio": thresholds.shock_at_exit_back_pressure_ratio,
        "isentropic_supersonic_exit_pressure_ratio": thresholds.isentropic_supersonic_exit_pressure_ratio,
        "subsonic_exit_mach_at_choking": thresholds.subsonic_exit_mach_at_choking,
        "supersonic_exit_mach": thresholds.supersonic_exit_mach,
    })
    np.savetxt(data_dir / "nozzle_geometry.csv",
        np.column_stack((geometry.x_m, geometry.area_m2, geometry.x_m / IN_TO_M, geometry.area_m2 / (IN_TO_M**2))),
        delimiter=",", header="x_m,area_m2,x_in,area_in2", comments="")
    fig, ax = plt.subplots(figsize=(9, 4.5), constrained_layout=True)
    ax.plot(geometry.x_m / IN_TO_M, geometry.area_m2 / (IN_TO_M**2))
    ax.axvline(geometry.throat_x_m / IN_TO_M, linestyle="--", label="Throat")
    ax.set(xlabel="Axial coordinate (in)", ylabel="Area (in²)", title="NASA CDV nozzle geometry")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.savefig(figures_dir / "nozzle_geometry.png", dpi=180)
    plt.close(fig)
    save_threshold_plot(figures_dir / "critical_pressure_regimes.png", thresholds)

    case_specs = [
        ("zero-flow", 1.0),
        ("subsonic-098", 0.98),
        ("nasa-p89", 0.89),
        ("choking-onset", thresholds.choking_back_pressure_ratio),
        ("internal-shock-082", 0.82),
        ("nasa-p75", 0.75),
        ("internal-shock-068", 0.68),
        ("shock-at-exit", thresholds.shock_at_exit_back_pressure_ratio),
        ("overexpanded-050", 0.50),
        ("supersonic-design", thresholds.isentropic_supersonic_exit_pressure_ratio),
        ("nasa-p16-rounded", 0.16),
        ("underexpanded-010", 0.10),
    ]
    case_rows, stored = [], {}
    for name, ratio in case_specs:
        case_dir = cases_dir / name
        case_dir.mkdir(parents=True, exist_ok=True)
        result = solve_nozzle(geometry, reservoir, float(ratio * reservoir.total_pressure_pa), gas)
        audit = audit_solution(result)
        write_profile_csv(result, case_dir / "profile.csv")
        summary = result.summary()
        summary.update({"case_name": name, "input_back_pressure_ratio": float(ratio), "audit": audit, "status": "computed"})
        write_json(case_dir / "summary.json", summary)
        plot_solution(result, case_dir / "profiles.png")
        stored[name] = result
        case_rows.append({
            "case_name": name, "back_pressure_ratio": float(ratio), "regime": result.regime.value,
            "mass_flow_rate_kg_s": result.mass_flow_rate_kg_s, "exit_mach": result.exit_mach,
            "exit_pressure_pa": result.exit_pressure_pa,
            "exit_pressure_over_p0": result.exit_pressure_pa / reservoir.total_pressure_pa,
            "back_pressure_pa": result.back_pressure_pa,
            "shock_position_m": "" if result.shock_position_m is None else result.shock_position_m,
            "shock_position_in": "" if result.shock_position_m is None else result.shock_position_m / IN_TO_M,
            "mass_flow_relative_spread": result.mass_flow_relative_spread,
            "audit_passed": bool(audit["passed"]),
        })
    write_csv(data_dir / "representative_cases.csv", list(case_rows[0].keys()), case_rows)

    sweep_ratios = sorted(set(
        [float(v) for v in np.linspace(0.02, 0.999, 55)]
        + [1.0, 0.89, 0.75, 0.16, float(thresholds.choking_back_pressure_ratio),
           float(thresholds.shock_at_exit_back_pressure_ratio),
           float(thresholds.isentropic_supersonic_exit_pressure_ratio)]
    ))
    sweep_rows = []
    for ratio in sweep_ratios:
        result = solve_nozzle(geometry, reservoir, float(ratio * reservoir.total_pressure_pa), gas)
        sweep_rows.append({
            "back_pressure_ratio": ratio, "back_pressure_pa": ratio * reservoir.total_pressure_pa,
            "regime": result.regime.value, "mass_flow_rate_kg_s": result.mass_flow_rate_kg_s,
            "exit_mach": result.exit_mach, "exit_pressure_pa": result.exit_pressure_pa,
            "exit_pressure_over_p0": result.exit_pressure_pa / reservoir.total_pressure_pa,
            "shock_position_m": "" if result.shock_position_m is None else result.shock_position_m,
            "shock_position_in": "" if result.shock_position_m is None else result.shock_position_m / IN_TO_M,
            "mass_flow_relative_spread": result.mass_flow_relative_spread,
            "audit_passed": bool(audit_solution(result)["passed"]),
        })
    write_csv(data_dir / "back_pressure_sweep.csv", list(sweep_rows[0].keys()), sweep_rows)
    plot_sweep(figures_dir, sweep_rows)

    xs = np.linspace(geometry.throat_x_m + 1e-5, geometry.x_m[-1] - 1e-5, 100)
    shock_curve_rows = [{
        "shock_position_m": float(x), "shock_position_in": float(x / IN_TO_M),
        "back_pressure_ratio": float(back_pressure_ratio_for_shock_position(float(x), geometry, gas)),
    } for x in xs]
    write_csv(data_dir / "shock_position_curve.csv", list(shock_curve_rows[0].keys()), shock_curve_rows)
    fig, ax = plt.subplots(figsize=(8.5, 5), constrained_layout=True)
    ax.plot([r["shock_position_in"] for r in shock_curve_rows],
            [r["back_pressure_ratio"] for r in shock_curve_rows], linewidth=1.5)
    ax.set(xlabel="Assumed normal-shock location (in)", ylabel="Predicted back-pressure ratio, pb/p0",
           title="Back pressure implied by a prescribed shock location")
    ax.grid(True, alpha=0.3)
    fig.savefig(figures_dir / "back_pressure_vs_shock_location.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
    for name in ("nasa-p89", "nasa-p75", "nasa-p16-rounded", "supersonic-design"):
        result = stored[name]
        axes[0].plot(result.x_m / IN_TO_M, result.mach, label=name)
        axes[1].plot(result.x_m / IN_TO_M, result.pressure_pa / reservoir.total_pressure_pa, label=name)
    axes[0].set(xlabel="Axial coordinate (in)", ylabel="Mach number", title="Mach profiles")
    axes[1].set(xlabel="Axial coordinate (in)", ylabel="Static pressure / p0", title="Pressure profiles")
    for ax in axes:
        ax.grid(True, alpha=0.25)
        ax.legend(fontsize=8)
    fig.suptitle("Representative NASA CDV and ideal-threshold cases")
    fig.savefig(figures_dir / "representative_profiles_overlay.png", dpi=180)
    plt.close(fig)

    animation_info = generate_shock_animation(
        figures_dir / "normal_shock_motion.gif", geometry, reservoir, gas, thresholds
    )

    reference_results, reference_errors = {}, {}
    if not args.skip_reference_download:
        for case_name, label in (("p89", "nasa-p89"), ("p75", "nasa-p75"), ("p16", "nasa-p16-rounded")):
            result = stored[label]
            references, metrics_by_case = {}, {}
            for key in (f"pressure_{case_name}", f"mach_{case_name}"):
                try:
                    ref = load_nasa_cdv_distribution(key, cache_directory=ref_dir, timeout_seconds=12.0)
                    references[key] = ref
                    metrics_by_case[key] = compare_to_reference(result, ref).as_dict()
                except Exception as exc:
                    reference_errors[key] = f"{type(exc).__name__}: {exc}"
            if references:
                try:
                    save_overlay_plot(figures_dir / f"{case_name}_reference_comparison.png",
                        case_name.upper(), result, references, reservoir.total_pressure_pa)
                except Exception as exc:
                    reference_errors[f"{case_name}_plot"] = f"{type(exc).__name__}: {exc}"
            reference_results[case_name] = metrics_by_case
    write_json(data_dir / "reference_comparison_metrics.json", {
        "source": "NASA Glenn Research Center CDV nozzle analytical distributions",
        "is_experimental_validation": False, "comparisons": reference_results,
        "errors": reference_errors,
        "note": "Metrics are reported only when each source dataset downloads and parses successfully.",
    })

    failed_cases = [row["case_name"] for row in case_rows if not row["audit_passed"]]
    failed_sweep = [row for row in sweep_rows if not row["audit_passed"]]
    regime_counts = {}
    for row in sweep_rows:
        regime_counts[row["regime"]] = regime_counts.get(row["regime"], 0) + 1

    write_json(data_dir / "run_results.json", {
        "completed_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
        "platform": platform.platform(), "numpy": np.__version__, "scipy": scipy.__version__,
        "matplotlib": matplotlib.__version__, "geometry_points": int(geometry.x_m.size),
        "representative_case_count": len(case_rows), "sweep_case_count": len(sweep_rows),
        "representative_audit_failures": failed_cases, "sweep_audit_failure_count": len(failed_sweep),
        "regime_sample_counts": regime_counts, "animation": animation_info,
        "reference_download_requested": not args.skip_reference_download, "reference_errors": reference_errors,
        "scientific_scope": "Analytical quasi-1D perfect-gas solver; not finite-volume CFD or experimental validation.",
    })

    report = [
        "# Full nozzle-solver run", "",
        f"- Completed (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"- Geometry stations: {geometry.x_m.size}",
        f"- Representative cases: {len(case_rows)}",
        f"- Back-pressure sweep points: {len(sweep_rows)}",
        f"- Sweep audit failures: {len(failed_sweep)}",
        "", "## Representative results", "",
        "| Case | pb/p0 | Regime | mdot (kg/s) | Exit Mach | Shock x (in) | Audit |",
        "|---|---:|---|---:|---:|---:|---|",
    ]
    for row in case_rows:
        shock = "—" if row["shock_position_in"] == "" else f'{float(row["shock_position_in"]):.6f}'
        report.append(
            f'| {row["case_name"]} | {float(row["back_pressure_ratio"]):.7f} | {row["regime"]} | '
            f'{float(row["mass_flow_rate_kg_s"]):.8g} | {float(row["exit_mach"]):.7f} | '
            f'{shock} | {"PASS" if row["audit_passed"] else "FAIL"} |'
        )
    report += [
        "", "## Generated artefacts", "",
        "- figures/normal_shock_motion.gif: shock-motion animation.",
        "- figures/representative_profiles_overlay.png: representative Mach and pressure profiles.",
        "- figures/mass_flow_vs_back_pressure.png: mass flow against back pressure.",
        "- figures/shock_position_vs_back_pressure.png: shock location against back pressure.",
        "- figures/critical_pressure_regimes.png: calculated threshold map.",
        "- data/back_pressure_sweep.csv: complete sweep table.",
        "- data/shock_position_curve.csv: pressure ratios for 100 prescribed shock positions.",
        "- data/critical_thresholds.json: model parameters and critical ratios.",
        "- data/reference_comparison_metrics.json: comparison metrics or external-download errors.",
        "", "NASA reference distributions are analytical comparisons, not experimental validation.",
        "The current model is analytical quasi-one-dimensional flow, not a finite-volume CFD solution.", ""
    ]
    (output / "README.md").write_text("\n".join(report), encoding="utf-8")
    print(f"OUTPUT_DIR={output.resolve()}")
    print(f"REPRESENTATIVE_CASES={len(case_rows)}")
    print(f"SWEEP_POINTS={len(sweep_rows)}")
    print(f"SWEEP_AUDIT_FAILURES={len(failed_sweep)}")
    print(f"REPRESENTATIVE_AUDIT_FAILURES={len(failed_cases)}")
    print(f"GIF_FRAMES={animation_info['frames']}")
    print(f"REFERENCE_ERRORS={len(reference_errors)}")
    print(f"REPORT={output / 'README.md'}")
    if failed_sweep or failed_cases:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

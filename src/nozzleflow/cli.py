"""Command-line runner for the quasi-one-dimensional nozzle solver."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
import sys

from . import __version__
from .diagnostics import audit_solution
from .geometry import nasa_cdv_geometry
from .io import write_profile_csv
from .models import GasModel, ReservoirState
from .solver import solve_nozzle


NASA_CASES={"p89":0.89,"p75":0.75,"p16":0.16}
NASA_P0_PA=6894.757293168
NASA_T0_K=100.0*5.0/9.0


def build_parser()->argparse.ArgumentParser:
    parser=argparse.ArgumentParser(
        prog="nozzleflow",
        description="Solve ideal quasi-1D converging-diverging nozzle flow and export verification evidence.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--back-pressure-ratio",type=float,default=None,
        help="Back pressure / reservoir total pressure, in (0, 1]. Default: 0.75.")
    parser.add_argument("--p0-pa",type=float,default=300_000.0,
        help="Reservoir total pressure in Pa (ignored for --nasa-case).")
    parser.add_argument("--t0-k",type=float,default=300.0,
        help="Reservoir total temperature in K (ignored for --nasa-case).")
    parser.add_argument("--nasa-case",choices=sorted(NASA_CASES),
        help="Run one published NASA CDV reference condition and use its reservoir state.")
    parser.add_argument("--points",type=int,default=501,
        help="Requested number of axial geometry stations (default: 501).")
    parser.add_argument("--out-dir",type=Path,default=Path("outputs/case"),
        help="Directory for profile CSV, summary JSON and optional plot.")
    parser.add_argument("--no-plot",action="store_true",
        help="Do not attempt to generate a plot (useful without the optional plotting extra).")
    parser.add_argument("--compare-nasa",action="store_true",
        help="Download and compare NASA pressure and Mach reference distributions; requires --nasa-case.")
    parser.add_argument("--reference-cache",type=Path,default=None,
        help="Optional directory for raw NASA .gen data cache, used with --compare-nasa.")
    parser.add_argument("--quiet",action="store_true",help="Suppress JSON summary on stdout.")
    return parser


def main(argv: list[str] | None = None)->int:
    parser=build_parser()
    args=parser.parse_args(argv)
    if args.compare_nasa and args.nasa_case is None:
        parser.error("--compare-nasa requires --nasa-case.")
    if args.nasa_case:
        ratio=NASA_CASES[args.nasa_case]
        p0,t0=NASA_P0_PA,NASA_T0_K
    else:
        ratio=0.75 if args.back_pressure_ratio is None else args.back_pressure_ratio
        p0,t0=args.p0_pa,args.t0_k
    if not 0.0 < ratio <= 1.0:
        parser.error("--back-pressure-ratio must be in (0, 1].")
    if not math.isfinite(p0) or p0 <= 0.0:
        parser.error("--p0-pa must be positive and finite.")
    if not math.isfinite(t0) or t0 <= 0.0:
        parser.error("--t0-k must be positive and finite.")
    if args.points < 3:
        parser.error("--points must be at least 3.")
    geometry=nasa_cdv_geometry(args.points)
    reservoir=ReservoirState(float(p0),float(t0))
    gas=GasModel()
    result=solve_nozzle(geometry,reservoir,ratio*reservoir.total_pressure_pa,gas)
    args.out_dir.mkdir(parents=True,exist_ok=True)
    write_profile_csv(result,args.out_dir/"profile.csv")
    report=result.summary()
    report["project_version"]=__version__
    report["inputs"]={
        "geometry":geometry.name,"requested_points":args.points,
        "actual_points_before_shock_duplication":int(geometry.x_m.size),
        "reservoir_total_pressure_pa":p0,"reservoir_total_temperature_k":t0,
        "back_pressure_ratio":ratio,"gas_name":gas.name,"gamma":gas.gamma,
        "gas_constant_j_kg_k":gas.gas_constant,
        "method":"quasi-1D analytical relations with bracketed internal-shock solve",
    }
    report["audit"]=audit_solution(result)
    if args.nasa_case:
        report["nasa_reference_case"]=args.nasa_case
    if args.compare_nasa:
        from .reference_data import load_nasa_cdv_distribution
        from .verification import compare_to_reference
        cache=args.reference_cache or (args.out_dir/"reference-data")
        refs={}
        try:
            for key in (f"pressure_{args.nasa_case}",f"mach_{args.nasa_case}"):
                ref=load_nasa_cdv_distribution(key,cache_directory=cache)
                refs[key]=compare_to_reference(result,ref).as_dict()
        except Exception as exc:
            print(f"Reference comparison failed: {exc}",file=sys.stderr)
            return 2
        report["nasa_reference_comparison"]=refs
    summary_path=args.out_dir/"summary.json"
    summary_path.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    if not args.no_plot:
        try:
            from .plotting import plot_solution
            plot_solution(result,args.out_dir/"profiles.png")
        except ImportError as exc:
            print(str(exc),file=sys.stderr)
    if not args.quiet:
        print(json.dumps(report,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())

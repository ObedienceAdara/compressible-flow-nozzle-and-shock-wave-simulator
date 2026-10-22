"""Run the three published NASA CDV back-pressure cases.

Install the optional plotting dependencies with:
    python -m pip install -e ".[plot]"
Then run:
    python examples/run_nasa_cdv_cases.py
This script writes outputs/nasa-p89, outputs/nasa-p75 and outputs/nasa-p16.
"""
from pathlib import Path

from nozzleflow.cli import main


def run() -> None:
    for case in ("p89", "p75", "p16"):
        code = main([
            "--nasa-case", case,
            "--out-dir", str(Path("outputs") / f"nasa-{case}"),
            "--no-plot",
        ])
        if code:
            raise SystemExit(code)


if __name__ == "__main__":
    run()

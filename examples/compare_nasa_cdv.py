"""Run and quantitatively compare the three NASA CDV analytical cases.

This script requires network access to download NASA's public .gen reference
files. It keeps raw files in each case's reference-data cache and writes
profiles and error metrics as JSON.
"""
from pathlib import Path
from nozzleflow.cli import main


def run() -> None:
    for case in ("p89","p75","p16"):
        out=Path("outputs")/f"nasa-cdv-{case}"
        code=main([
            "--nasa-case",case,
            "--compare-nasa",
            "--out-dir",str(out),
            "--no-plot",
        ])
        if code != 0:
            raise SystemExit(code)
        print(f"Completed {case}: {out / 'summary.json'}")


if __name__=="__main__":
    run()

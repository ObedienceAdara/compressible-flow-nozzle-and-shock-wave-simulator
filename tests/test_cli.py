import json
from nozzleflow.cli import main


def test_cli_exports_profile_and_summary_for_internal_shock(tmp_path):
    out=tmp_path/"case-p75"
    code=main(["--nasa-case","p75","--out-dir",str(out),"--no-plot","--quiet"])
    assert code==0
    assert (out/"profile.csv").exists()
    summary=json.loads((out/"summary.json").read_text(encoding="utf-8"))
    assert summary["regime"]=="internal_normal_shock"
    assert summary["audit"]["passed"] is True
    assert summary["shock_position_m"] is not None


def test_cli_runs_custom_case_without_plot(tmp_path):
    out=tmp_path/"custom"
    code=main(["--p0-pa","200000","--t0-k","300","--back-pressure-ratio","0.89",
               "--points","101","--out-dir",str(out),"--no-plot","--quiet"])
    assert code==0
    summary=json.loads((out/"summary.json").read_text(encoding="utf-8"))
    assert summary["regime"]=="unchoked_subsonic"
    assert summary["inputs"]["actual_points_before_shock_duplication"]>=101


def test_cli_rejects_reference_comparison_without_a_case():
    import pytest
    with pytest.raises(SystemExit) as exc:
        main(["--compare-nasa","--no-plot"])
    assert exc.value.code==2


def test_cli_version_flag_reports_installed_project_version(capsys):
    import pytest
    from nozzleflow import __version__

    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"nozzleflow {__version__}"


def test_cli_rejects_nonpositive_or_nonfinite_reservoir_conditions():
    import pytest

    for argument, value in (("--p0-pa", "0"), ("--p0-pa", "nan"), ("--t0-k", "-1"), ("--t0-k", "inf")):
        with pytest.raises(SystemExit) as exc:
            main([argument, value, "--back-pressure-ratio", "0.75", "--no-plot", "--quiet"])
        assert exc.value.code == 2

"""Release metadata consistency checks for source and packaged distributions."""
from __future__ import annotations

import re
from pathlib import Path

from nozzleflow import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_project_runtime_and_citation_versions_are_aligned():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    project_match = re.search(r'(?m)^version\s*=\s*"([^"]+)"\s*$', pyproject)
    citation_match = re.search(r"(?m)^version:\s*([0-9]+\.[0-9]+\.[0-9]+)\s*$", citation)

    assert project_match is not None
    assert citation_match is not None
    assert project_match.group(1) == __version__ == citation_match.group(1)


def test_review_facing_files_and_readme_figures_exist():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert (ROOT / "LICENSE").is_file()
    assert (ROOT / "CHANGELOG.md").is_file()
    assert (ROOT / "docs" / "verification-traceability.md").is_file()
    assert (ROOT / "reports" / "verification-report-2026-10-23.md").is_file()
    assert "docs/figures/critical-pressure-regimes.svg" in readme
    assert "docs/figures/shock-position-vs-back-pressure.svg" in readme

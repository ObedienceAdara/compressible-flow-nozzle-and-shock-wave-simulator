import numpy as np
import pytest
from nozzleflow.reference_data import NASA_CDV_DATASETS, parse_nasa_gen
from nozzleflow.verification import compare_to_reference
from nozzleflow import ReservoirState, nasa_cdv_geometry, solve_nozzle


def test_parser_skips_header_and_converts_units():
    text="""CD Nozzle. Axial Static Pressure. Pexit = 0.89 psi
x (in)
p (psi)
1
Analytic Solution
2
0.0 0.95
10.0 0.89
"""
    ref=parse_nasa_gen(text,"pressure_pa","https://example.invalid/reference","test")
    assert ref.x_m.tolist()==pytest.approx([0.0,0.254])
    assert ref.values.tolist()==pytest.approx([0.95*6894.757293168,0.89*6894.757293168])
    assert ref.quantity=="pressure_pa"


def test_parser_preserves_rows_and_rejects_unknown_quantity():
    text="header\n0 0.2\n1.0 0.4\n0.9 0.8\n"
    with pytest.raises(ValueError):
        parse_nasa_gen(text,"pressure")
    with pytest.raises(ValueError):
        parse_nasa_gen("not data\n","mach")


def test_dataset_registry_contains_all_six_published_distributions():
    assert set(NASA_CDV_DATASETS)=={
        "pressure_p89","mach_p89","pressure_p75","mach_p75","pressure_p16","mach_p16"
    }


def test_reference_comparison_handles_shock_as_two_sided_discontinuity():
    geometry=nasa_cdv_geometry(501)
    reservoir=ReservoirState(6894.757293168,100.0*5.0/9.0)
    sol=solve_nozzle(geometry,reservoir,0.75*reservoir.total_pressure_pa)
    xshock=sol.shock_position_m
    x_ref=np.array([sol.x_m[0],xshock-1e-6,xshock,xshock+1e-6,sol.x_m[-1]])
    y_ref=np.interp(x_ref,sol.x_m,sol.mach)
    y_ref[2]=123.0 # deliberately wrong datum exactly on shock; it should be excluded.
    from nozzleflow.reference_data import ReferenceDistribution
    ref=ReferenceDistribution(x_ref,y_ref,"mach","source-url","synthetic test")
    metrics=compare_to_reference(sol,ref)
    assert metrics.n_points==4
    assert metrics.n_excluded_at_discontinuity==1
    assert metrics.max_absolute_error<1e-6


def test_reference_comparison_rejects_out_of_domain_data():
    geometry=nasa_cdv_geometry(101)
    reservoir=ReservoirState(200000.0,300.0)
    sol=solve_nozzle(geometry,reservoir,0.89*reservoir.total_pressure_pa)
    from nozzleflow.reference_data import ReferenceDistribution
    ref=ReferenceDistribution(np.array([-1.0,0.1]),np.array([0.2,0.3]),"mach","","outside")
    with pytest.raises(ValueError):
        compare_to_reference(sol,ref)

from nozzleflow import FlowRegime, ReservoirState, nasa_cdv_geometry, solve_nozzle


def test_solution_accepts_geometry_starting_at_x_zero_and_zero_flow():
    geometry=nasa_cdv_geometry(101)
    reservoir=ReservoirState(100_000.0,300.0)
    solution=solve_nozzle(geometry,reservoir,reservoir.total_pressure_pa)
    assert solution.x_m[0]==0.0
    assert solution.regime is FlowRegime.NO_FLOW
    assert solution.mass_flow_rate_kg_s==0.0
    assert solution.mass_flow_relative_spread==0.0

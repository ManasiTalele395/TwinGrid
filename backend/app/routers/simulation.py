
from fastapi import APIRouter

from app.schemas.simulation import SimRequest, SimResult


router = APIRouter(
    prefix="/api/simulation",
    tags=["Simulation Contracts"],
)


@router.post(
    "/validate",
    response_model=SimRequest,
    summary="Validate simulation input",
)
def validate_simulation_request(request: SimRequest):

    # Pydantic validates the geometry and scenario
    # before this function receives the request.

    return request


@router.get(
    "/result-example",
    response_model=SimResult,
    summary="Get example simulation result structure",
)
def get_result_example():

    rows = 6
    cols = 8

    # Illustrative data only.
    # The actual NumPy simulation will replace this later.
    grid = [
        [25.0 for _ in range(cols)]
        for _ in range(rows)
    ]

    return SimResult(
        rows=rows,
        cols=cols,
        time_min=[0.0],
        temperature_grids_c=[grid],
        max_temp_c=25.0,
        mean_temp_c=25.0,
        hotspot_cells=[],
        risk_level="low",
    )

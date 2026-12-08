
"""
TwinGrid - Simulation API Router
"""

import logging

from fastapi import APIRouter, HTTPException

from app.schemas.simulation import SimRequest, SimResult
from app.physics.thermal_solver import run_thermal_simulation

router = APIRouter()

logger = logging.getLogger(__name__)


@router.post(
    "/simulate",
    response_model=SimResult,
    summary="Run battery thermal simulation"
)
def simulate_battery(request: SimRequest):

    try:
        geometry = request.geometry
        scenario = request.scenario

        result = run_thermal_simulation(
            geometry,
            scenario
        )

        return SimResult(
    rows=geometry.rows,
    cols=geometry.cols,
    time_min=result["time_min"],
    temperature_grids_c=result["temperature_grids"],
    max_temp_c=result["max_temp_c"],
    mean_temp_c=result["mean_temp_c"],
    hotspot_cells=result["hotspot_cells"],
    risk_level=(
        "medium"
        if result["risk_level"] == "moderate"
        else result["risk_level"]
    )
)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:
        logger.exception("Thermal simulation failed")

        raise HTTPException(
            status_code=500,
            detail=f"Simulation failed: {str(error)}"
        )

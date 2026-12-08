
from fastapi import APIRouter
from app.schemas import (
    ScenarioConfig,
    GeometryConfig
)
from pydantic import BaseModel

router = APIRouter()


class SimulationRequest(BaseModel):
    scenario: ScenarioConfig
    geometry: GeometryConfig


@router.post("/simulate")
def simulate(request: SimulationRequest):

    scenario = request.scenario
    geometry = request.geometry

    # Temporary mock temperature grid
    temperature_grid = [
        [32, 34, 36, 34],
        [35, 42, 48, 39],
        [37, 51, 58, 43],
        [33, 38, 40, 35]
    ]

    return {
        "status": "success",
        "simulation_mode": "mock",

        "scenario": scenario.model_dump(),
        "geometry": geometry.model_dump(),

        "temperature_grid": temperature_grid,

        "maximum_temperature": 58,
        "minimum_temperature": 32,
        "average_temperature": 39.2,

        "risk_level": "warning"
    }

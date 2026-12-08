
from fastapi import APIRouter

from app.schemas.geometry import (
    Geometry,
    GridPosition,
    EngineeringLimits,
)


router = APIRouter(
    prefix="/api/geometry",
    tags=["Geometry"],
)


@router.get(
    "/default",
    response_model=Geometry,
    summary="Get default battery geometry",
)
def get_default_geometry():

    return Geometry(
        rows=6,
        cols=8,
        cell_spacing_mm=8.0,
        channel_width_mm=4.0,

        # A simple coolant path along row 2.
        channel_routing=[
            GridPosition(row=2, col=col)
            for col in range(8)
        ],

        # Two example heat-pipe positions.
        heat_pipes=[
            GridPosition(row=1, col=2),
            GridPosition(row=4, col=5),
        ],

        limits=EngineeringLimits(
            min_cell_spacing_mm=2.0,
            max_channel_width_mm=10.0,
            max_footprint_mm2=50000.0,
        ),
    )

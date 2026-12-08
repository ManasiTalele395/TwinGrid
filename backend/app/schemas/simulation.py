
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.geometry import Geometry, GridPosition
from app.schemas.scenario import Scenario


class SimRequest(BaseModel):
    """Complete input for one battery simulation."""

    geometry: Geometry
    scenario: Scenario


class HotspotCell(GridPosition):
    """A battery cell identified as a thermal hotspot."""

    temperature_c: float


class SimResult(BaseModel):
    """Shared output contract for thermal simulation."""

    rows: int = Field(ge=1, le=20)
    cols: int = Field(ge=1, le=20)

    time_min: list[float]

    temperature_grids_c: list[list[list[float]]]

    max_temp_c: float

    mean_temp_c: float

    hotspot_cells: list[HotspotCell] = Field(
        default_factory=list
    )

    risk_level: Literal[
        "low",
        "medium",
        "high",
        "critical"
    ]

    @model_validator(mode="after")
    def validate_temperature_grids(self):

        if len(self.time_min) != len(self.temperature_grids_c):
            raise ValueError(
                "Time array and temperature grid count must match."
            )

        for grid in self.temperature_grids_c:

            if len(grid) != self.rows:
                raise ValueError(
                    "Temperature grid row count is incorrect."
                )

            for row in grid:
                if len(row) != self.cols:
                    raise ValueError(
                        "Temperature grid column count is incorrect."
                    )

        for hotspot in self.hotspot_cells:
            if hotspot.row >= self.rows or hotspot.col >= self.cols:
                raise ValueError(
                    "Hotspot position is outside the temperature grid."
                )

        return self

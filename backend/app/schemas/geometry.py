
from pydantic import BaseModel, Field, model_validator


class GridPosition(BaseModel):
    """A position inside the battery grid. Uses zero-based indexing."""

    row: int = Field(ge=0, le=19)
    col: int = Field(ge=0, le=19)


class EngineeringLimits(BaseModel):
    """Physical constraints for the battery pack."""

    min_cell_spacing_mm: float = Field(
        default=2.0,
        ge=0.5,
        le=50.0
    )

    max_channel_width_mm: float = Field(
        default=10.0,
        gt=0,
        le=50.0
    )

    max_footprint_mm2: float = Field(
        default=50000.0,
        gt=0
    )


class Geometry(BaseModel):
    """Shared battery geometry contract."""

    rows: int = Field(default=6, ge=1, le=20)
    cols: int = Field(default=8, ge=1, le=20)

    cell_spacing_mm: float = Field(
        default=8.0,
        gt=0,
        le=50.0
    )

    channel_width_mm: float = Field(
        default=4.0,
        gt=0,
        le=50.0
    )

    channel_routing: list[GridPosition] = Field(
        default_factory=list
    )

    heat_pipes: list[GridPosition] = Field(
        default_factory=list
    )

    limits: EngineeringLimits = Field(
        default_factory=EngineeringLimits
    )

    @model_validator(mode="after")
    def validate_geometry(self):

        # Minimum cell spacing
        if self.cell_spacing_mm < self.limits.min_cell_spacing_mm:
            raise ValueError(
                "Cell spacing is below the engineering minimum."
            )

        # Maximum channel width
        if self.channel_width_mm > self.limits.max_channel_width_mm:
            raise ValueError(
                "Channel width exceeds the engineering maximum."
            )

        # Approximate grid footprint using cell pitch.
        estimated_footprint = (
            self.rows
            * self.cols
            * self.cell_spacing_mm ** 2
        )

        if estimated_footprint > self.limits.max_footprint_mm2:
            raise ValueError(
                "Battery footprint exceeds the engineering limit."
            )

        # Ensure coolant routing positions are inside the grid.
        for position in self.channel_routing:
            if position.row >= self.rows or position.col >= self.cols:
                raise ValueError(
                    "Channel routing position is outside the battery grid."
                )

        # Ensure heat pipes are inside the grid.
        for position in self.heat_pipes:
            if position.row >= self.rows or position.col >= self.cols:
                raise ValueError(
                    "Heat pipe position is outside the battery grid."
                )

        return self

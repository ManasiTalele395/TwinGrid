
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Scenario(BaseModel):
    """Shared battery operating scenario contract."""

    ambient_temp_c: float = Field(
        default=25.0,
        description="Ambient temperature in Celsius"
    )

    cooling_blockage_pct: float = Field(
        default=0.0,
        description="Percentage of coolant channel blockage"
    )

    pump_efficiency_pct: float = Field(
        default=90.0,
        description="Coolant pump efficiency percentage"
    )

    charging_mode: Literal[
        "idle",
        "normal",
        "fast",
        "back_to_back_fast"
    ] = "normal"

    initial_soc_pct: float = Field(
        default=50.0,
        description="Initial battery state of charge"
    )

    duration_min: float = Field(
        default=30.0,
        description="Simulation duration in minutes"
    )

    @field_validator("ambient_temp_c", mode="before")
    @classmethod
    def clamp_ambient_temperature(cls, value):
        value = float(value)
        return max(-40.0, min(85.0, value))

    @field_validator("cooling_blockage_pct", mode="before")
    @classmethod
    def clamp_blockage(cls, value):
        value = float(value)
        return max(0.0, min(100.0, value))

    @field_validator("pump_efficiency_pct", mode="before")
    @classmethod
    def clamp_pump_efficiency(cls, value):
        value = float(value)
        return max(0.0, min(100.0, value))

    @field_validator("initial_soc_pct", mode="before")
    @classmethod
    def clamp_initial_soc(cls, value):
        value = float(value)
        return max(0.0, min(100.0, value))

    @field_validator("duration_min", mode="before")
    @classmethod
    def clamp_duration(cls, value):
        value = float(value)
        return max(1.0, min(240.0, value))

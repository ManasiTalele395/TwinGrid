
from pydantic import BaseModel, Field
from typing import Literal


class ScenarioConfig(BaseModel):
    ambient_temperature: float = Field(
        default=25,
        ge=-20,
        le=60
    )

    valve_blockage_percent: float = Field(
        default=0,
        ge=0,
        le=100
    )

    pump_efficiency: float = Field(
        default=1.0,
        ge=0,
        le=1
    )

    charging_mode: Literal[
        "normal",
        "fast",
        "discharging",
        "idle"
    ] = "normal"

    consecutive_charging_cycles: int = Field(
        default=1,
        ge=1,
        le=10
    )

    initial_soc: float = Field(
        default=50,
        ge=0,
        le=100
    )

    duration_minutes: int = Field(
        default=30,
        ge=1,
        le=120
    )


class GeometryConfig(BaseModel):
    center_cell_spacing: float = Field(
        default=5,
        ge=2,
        le=15
    )

    edge_cell_spacing: float = Field(
        default=3,
        ge=2,
        le=15
    )

    channel_width: float = Field(
        default=4,
        ge=2,
        le=12
    )

    baffle_count: int = Field(
        default=0,
        ge=0,
        le=8
    )

    flow_rate: float = Field(
        default=1.0,
        ge=0.1,
        le=3.0
    )

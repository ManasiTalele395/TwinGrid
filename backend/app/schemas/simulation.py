
from pydantic import BaseModel, Field


class ScenarioConfig(BaseModel):
    ambient_temperature: float = Field(ge=-50, le=100)
    valve_blockage_percent: float = Field(ge=0, le=100)
    pump_efficiency: float = Field(gt=0, le=1)
    charging_mode: str
    consecutive_charging_cycles: int = Field(ge=1)
    initial_soc: float = Field(ge=0, le=100)
    duration_minutes: float = Field(gt=0)


class GeometryConfig(BaseModel):
    center_cell_spacing: float = Field(gt=0)
    edge_cell_spacing: float = Field(gt=0)
    channel_width: float = Field(gt=0)
    baffle_count: int = Field(ge=0)
    flow_rate: float = Field(gt=0)

class SimulationRequest(BaseModel):
    scenario: ScenarioConfig
    geometry: GeometryConfig
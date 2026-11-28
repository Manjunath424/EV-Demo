from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict, model_validator


# -------------------------------
# CHARGING PLANNER
# -------------------------------

class ChargeEstimateRequest(BaseModel):

    battery_capacity_kwh: float = Field(gt=0, le=500)

    current_soc: float = Field(ge=0, le=100)

    target_soc: float = Field(gt=0, le=100)

    charger_power_kw: float = Field(gt=0, le=500)

    electricity_price: float = Field(ge=0, le=1000)

    temperature_c: float = Field(ge=-40, le=80)

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_soc(self):
        if self.target_soc <= self.current_soc:
            raise ValueError(
                "Target SOC must be greater than current SOC."
            )
        return self


class ChargingAssumptions(BaseModel):

    charging_efficiency: float

    taper_threshold_soc: float

    temperature_factor: float

    explanation: str


class ChargeEstimateResponse(BaseModel):

    energy_required_kwh: float

    estimated_duration_minutes: float

    estimated_cost: float

    starting_soc: float

    target_soc: float

    assumptions: Optional[ChargingAssumptions] = None


# -------------------------------
# VEHICLE
# -------------------------------

class VehicleCreate(BaseModel):

    make: str = Field(min_length=1, max_length=100)

    model: str = Field(min_length=1, max_length=100)

    battery_capacity: float = Field(gt=0, le=500)

    current_soc: float = Field(ge=0, le=100)

    estimated_range: float = Field(gt=0, le=2000)

    battery_temperature: float = Field(ge=-40, le=80)

    model_config = ConfigDict(extra="forbid")


class VehicleResponse(VehicleCreate):

    id: int

    model_config = ConfigDict(from_attributes=True)


# -------------------------------
# CHARGING STATIONS
# -------------------------------

class StationResponse(BaseModel):

    id: int

    name: str

    location: str

    connector_type: str

    power_kw: float

    price_per_kwh: float

    rating: float

    available: bool

    latitude: Optional[float] = None

    longitude: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class StationSearchResponse(BaseModel):

    total: int

    stations: list[StationResponse]


# -------------------------------
# CHARGING HISTORY
# -------------------------------

class ChargingSessionResponse(BaseModel):

    id: int

    start_soc: float

    target_soc: float

    energy_kwh: float

    charging_cost: float

    charging_duration_minutes: float

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------------
# DASHBOARD
# -------------------------------

class DashboardResponse(BaseModel):

    total_vehicles: int = 0

    total_charging_sessions: int = 0

    total_energy_consumed: float = 0

    total_charging_cost: float = 0

    recent_sessions: list[ChargingSessionResponse] = []


# -------------------------------
# BATTERY INSIGHTS
# -------------------------------

class BatteryInsight(BaseModel):

    category: str

    severity: str

    title: str

    message: str

    recommendation: str


class BatteryInsightsResponse(BaseModel):

    battery_health_status: str

    insights: list[BatteryInsight]


# -------------------------------
# HEALTH CHECK
# -------------------------------

class HealthResponse(BaseModel):

    status: str

    application: str

    version: str
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.charging_math import estimate_charge

router = APIRouter(prefix="/api/planner", tags=["Charging Planner"])


class ChargePlanRequest(BaseModel):
    battery_capacity_kwh: float = Field(gt=0, le=500)
    current_soc: float = Field(ge=0, le=100)
    target_soc: float = Field(ge=0, le=100)
    charger_power_kw: float = Field(gt=0, le=500)
    electricity_price: float = Field(ge=0, le=1000)
    temperature_c: float = Field(default=25, ge=-40, le=80)


@router.post("/estimate")
def create_charge_estimate(request: ChargePlanRequest):
    try:
        estimate = estimate_charge(
            battery_capacity_kwh=request.battery_capacity_kwh,
            current_soc=request.current_soc,
            target_soc=request.target_soc,
            charger_power_kw=request.charger_power_kw,
            electricity_price=request.electricity_price,
            temperature_c=request.temperature_c,
        )

        return {
            "energy_required_kwh": estimate.energy_required_kwh,
            "estimated_duration_minutes": estimate.estimated_duration_minutes,
            "estimated_cost": estimate.estimated_cost,
            "starting_soc": estimate.starting_soc,
            "target_soc": estimate.target_soc,
            "assumptions": estimate.assumptions,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error
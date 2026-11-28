from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.battery_rules import get_battery_insights

router = APIRouter(prefix="/api/insights", tags=["Battery Insights"])


class BatteryInsightRequest(BaseModel):
    current_soc: float = Field(ge=0, le=100)
    temperature_c: float = Field(ge=-40, le=100)
    battery_health: float = Field(default=100.0, ge=0, le=100)


@router.post("/")
def analyze_battery(request: BatteryInsightRequest):
    try:
        insights = get_battery_insights(
            current_soc=request.current_soc,
            temperature_c=request.temperature_c,
            battery_health=request.battery_health,
        )

        return {
            "status": "success",
            "insights": [
                {
                    "level": insight.level,
                    "title": insight.title,
                    "message": insight.message,
                    "recommendation": insight.recommendation,
                }
                for insight in insights
            ],
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
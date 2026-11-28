from fastapi import APIRouter

from app.services.battery_rules import get_battery_insights
from app.services.stations_data import get_demo_stations

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/")
def get_dashboard():
    stations = get_demo_stations()

    available_stations = [
        station for station in stations if station["available"]
    ]

    insights = get_battery_insights(
        current_soc=65,
        temperature_c=25,
        battery_health=95,
    )

    return {
        "application": "ChargeWise",
        "summary": {
            "total_stations": len(stations),
            "available_stations": len(available_stations),
            "unavailable_stations": len(stations) - len(available_stations),
        },
        "battery_insights": [
            {
                "level": insight.level,
                "title": insight.title,
                "message": insight.message,
                "recommendation": insight.recommendation,
            }
            for insight in insights
        ],
        "stations": stations,
        "data_source": "Sample demo data — not live station availability",
    }
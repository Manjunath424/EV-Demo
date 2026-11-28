from fastapi import APIRouter, HTTPException, Query

from app.security.validation import validate_location, validate_connector_type
from app.services.stations_data import search_demo_stations, get_demo_stations

router = APIRouter(prefix="/api/stations", tags=["Stations"])


@router.get("/")
def list_stations(
    location: str = Query(default="", max_length=100),
    connector_type: str = Query(default="", max_length=30),
):
    try:
        # Validate and normalize location
        if location:
            location = validate_location(location)

        # Validate connector type
        if connector_type:
            connector_type = validate_connector_type(connector_type)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    stations = search_demo_stations(
        location=location,
        connector_type=connector_type,
    )

    return stations


@router.get("/types")
def connector_types():
    return [
        "CCS2",
        "Type 2",
        "CHAdeMO",
        "GB/T",
    ]
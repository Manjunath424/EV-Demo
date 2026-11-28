DEMO_STATIONS = [
    {
        "name": "ChargeWise Central",
        "location": "MG Road, Bengaluru",
        "connector_type": "CCS2",
        "power_kw": 60.0,
        "price_per_kwh": 18.0,
        "rating": 4.8,
        "available": True,
        "latitude": 12.9756,
        "longitude": 77.6066,
    },
    {
        "name": "Green Energy Hub",
        "location": "Whitefield, Bengaluru",
        "connector_type": "CCS2",
        "power_kw": 120.0,
        "price_per_kwh": 20.0,
        "rating": 4.7,
        "available": True,
        "latitude": 12.9698,
        "longitude": 77.7500,
    },
    {
        "name": "EV Fast Charge Point",
        "location": "Electronic City, Bengaluru",
        "connector_type": "Type 2",
        "power_kw": 22.0,
        "price_per_kwh": 15.0,
        "rating": 4.5,
        "available": False,
        "latitude": 12.8452,
        "longitude": 77.6602,
    },
    {
        "name": "North Bengaluru Charge Hub",
        "location": "Hebbal, Bengaluru",
        "connector_type": "CCS2",
        "power_kw": 50.0,
        "price_per_kwh": 17.5,
        "rating": 4.6,
        "available": True,
        "latitude": 13.0358,
        "longitude": 77.5970,
    },
]


def get_demo_stations():
    """Return a copy of the sample station records."""
    return [station.copy() for station in DEMO_STATIONS]


def search_demo_stations(location=None, connector_type=None):
    """Filter sample stations by location and connector type."""
    results = get_demo_stations()

    if location:
        search_location = location.strip().lower()
        results = [
            station
            for station in results
            if search_location in station["location"].lower()
        ]

    if connector_type:
        search_connector = connector_type.strip().lower()
        results = [
            station
            for station in results
            if search_connector in station["connector_type"].lower()
        ]

    return results
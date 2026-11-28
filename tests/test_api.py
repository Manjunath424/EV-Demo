from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "ChargeWise" in response.text


def test_health_endpoint():
    response = client.get("/api/health/")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"


def test_dashboard_endpoint():
    response = client.get("/api/dashboard/")
    assert response.status_code == 200

    data = response.json()
    assert "summary" in data
    assert "battery_insights" in data
    assert "stations" in data


def test_stations_endpoint():
    response = client.get("/api/stations/")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)


def test_station_types_endpoint():
    response = client.get("/api/stations/types")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)


def test_charging_planner_endpoint():
    payload = {
        "battery_capacity_kwh": 60,
        "current_soc": 20,
        "target_soc": 80,
        "charger_power_kw": 60,
        "electricity_price": 12,
        "temperature_c": 25,
    }

    response = client.post("/api/planner/estimate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "estimated_cost" in data
    assert "estimated_duration_minutes" in data


def test_invalid_planner_request():
    payload = {
        "battery_capacity_kwh": 60,
        "current_soc": 90,
        "target_soc": 50,
        "charger_power_kw": 60,
        "electricity_price": 12,
        "temperature_c": 25,
    }

    response = client.post("/api/planner/estimate", json=payload)

    assert response.status_code in (400, 422)


def test_battery_insights_endpoint():
    payload = {
        "current_soc": 15,
        "temperature_c": 45,
        "battery_health": 75,
    }

    response = client.post("/api/insights/", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)


def test_invalid_battery_insights():
    payload = {
        "current_soc": 150,
        "temperature_c": 45,
        "battery_health": 75,
    }

    response = client.post("/api/insights/", json=payload)

    assert response.status_code in (400, 422)
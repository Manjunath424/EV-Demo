import pytest

from app.services.charging_math import estimate_charge


def test_basic_charging_estimate():
    result = estimate_charge(
        battery_capacity_kwh=60,
        current_soc=20,
        target_soc=80,
        charger_power_kw=60,
        electricity_price=12,
        temperature_c=25,
    )

    # 60kWh * (80-20)/100 = 36 kWh added, with a 10% charging loss applied
    # to get the energy actually drawn from the charger.
    assert result.energy_required_kwh == pytest.approx(36.0 / 0.90)
    assert result.estimated_cost == pytest.approx((36.0 / 0.90) * 12)
    assert result.estimated_duration_minutes > 0
    assert result.starting_soc == 20
    assert result.target_soc == 80


def test_charging_above_80_percent_takes_longer_per_kwh():
    result_to_80 = estimate_charge(
        battery_capacity_kwh=60,
        current_soc=20,
        target_soc=80,
        charger_power_kw=60,
        electricity_price=12,
        temperature_c=25,
    )

    result_to_100 = estimate_charge(
        battery_capacity_kwh=60,
        current_soc=20,
        target_soc=100,
        charger_power_kw=60,
        electricity_price=12,
        temperature_c=25,
    )

    # Charging the last 20% (above the taper threshold) is much slower
    # per kWh than the first 60%, so total duration should jump a lot
    # more than the proportional increase in energy would suggest.
    assert result_to_100.estimated_duration_minutes > result_to_80.estimated_duration_minutes * 1.3


def test_cold_weather_reduces_charging_speed():
    normal = estimate_charge(
        battery_capacity_kwh=60,
        current_soc=20,
        target_soc=80,
        charger_power_kw=60,
        electricity_price=12,
        temperature_c=25,
    )

    cold = estimate_charge(
        battery_capacity_kwh=60,
        current_soc=20,
        target_soc=80,
        charger_power_kw=60,
        electricity_price=12,
        temperature_c=-5,
    )

    assert cold.estimated_duration_minutes > normal.estimated_duration_minutes


def test_charging_cost_calculation():
    result = estimate_charge(
        battery_capacity_kwh=75,
        current_soc=30,
        target_soc=90,
        charger_power_kw=50,
        electricity_price=10,
        temperature_c=25,
    )

    energy_added = 75 * (90 - 30) / 100.0
    expected_energy_required = energy_added / 0.90

    assert result.energy_required_kwh == pytest.approx(expected_energy_required)
    assert result.estimated_cost == pytest.approx(expected_energy_required * 10)


def test_invalid_soc_range():
    with pytest.raises(ValueError):
        estimate_charge(
            battery_capacity_kwh=60,
            current_soc=90,
            target_soc=50,
            charger_power_kw=60,
            electricity_price=12,
            temperature_c=25,
        )


def test_invalid_battery_capacity():
    with pytest.raises(ValueError):
        estimate_charge(
            battery_capacity_kwh=0,
            current_soc=20,
            target_soc=80,
            charger_power_kw=60,
            electricity_price=12,
            temperature_c=25,
        )


def test_invalid_charger_power():
    with pytest.raises(ValueError):
        estimate_charge(
            battery_capacity_kwh=60,
            current_soc=20,
            target_soc=80,
            charger_power_kw=0,
            electricity_price=12,
            temperature_c=25,
        )

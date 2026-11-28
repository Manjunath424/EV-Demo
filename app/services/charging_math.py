"""
Charging time, cost, and energy estimation.

Models a realistic (if simplified) DC fast-charging curve:
- Below a taper threshold (80% SOC) the charger delivers close to its
  rated power, adjusted for ambient temperature.
- Above the taper threshold, charging speed drops sharply to protect
  the battery (manufacturers commonly taper charge rates above ~80%).
- A charging efficiency factor accounts for energy lost as heat, so the
  energy actually drawn from the grid/charger is slightly higher than
  the energy added to the battery.
"""

from dataclasses import dataclass, field
from typing import Optional

# Charging tapers sharply above this state of charge.
TAPER_THRESHOLD_SOC = 80.0

# Fraction of rated charger power still available above the taper threshold.
TAPER_POWER_FACTOR = 0.35

# Round-trip charging efficiency (energy delivered to battery / energy drawn).
CHARGING_EFFICIENCY = 0.90


@dataclass
class ChargeEstimate:
    energy_required_kwh: float
    estimated_duration_minutes: float
    estimated_cost: float
    starting_soc: float
    target_soc: float
    assumptions: Optional[dict] = field(default=None)


def _temperature_factor(temperature_c: float) -> float:
    """
    Return a multiplier (0-1] applied to charger power based on ambient
    battery temperature. Cold batteries accept charge far more slowly;
    very hot batteries are also throttled for safety.
    """
    if temperature_c < 0:
        # Linearly scale down to 40% power at -20C, floor at 25%.
        factor = 1.0 - (abs(temperature_c) / 20.0) * 0.6
        return max(0.25, factor)

    if temperature_c <= 35:
        return 1.0

    if temperature_c <= 45:
        # Mild derating in warm conditions.
        return 1.0 - ((temperature_c - 35) / 10.0) * 0.15

    # Hot battery: stronger derating for safety.
    return max(0.5, 0.85 - ((temperature_c - 45) / 35.0) * 0.35)


def estimate_charge(
    battery_capacity_kwh: float,
    current_soc: float,
    target_soc: float,
    charger_power_kw: float,
    electricity_price: float,
    temperature_c: float = 25.0,
) -> ChargeEstimate:
    """
    Estimate the energy, time, and cost required to charge a battery
    from ``current_soc`` to ``target_soc``.

    Raises:
        ValueError: if any input is missing, non-numeric, or out of a
            physically sensible range.
    """
    values = {
        "battery_capacity_kwh": battery_capacity_kwh,
        "current_soc": current_soc,
        "target_soc": target_soc,
        "charger_power_kw": charger_power_kw,
        "electricity_price": electricity_price,
        "temperature_c": temperature_c,
    }

    for name, value in values.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{name} must be numeric.")
        if not float("-inf") < value < float("inf"):
            raise ValueError(f"{name} must be a finite number.")

    if battery_capacity_kwh <= 0:
        raise ValueError("Battery capacity must be greater than 0 kWh.")

    if charger_power_kw <= 0:
        raise ValueError("Charger power must be greater than 0 kW.")

    if electricity_price < 0:
        raise ValueError("Electricity price cannot be negative.")

    if not 0 <= current_soc <= 100:
        raise ValueError("Current state of charge must be between 0 and 100.")

    if not 0 <= target_soc <= 100:
        raise ValueError("Target state of charge must be between 0 and 100.")

    if target_soc <= current_soc:
        raise ValueError("Target SOC must be greater than current SOC.")

    if not -40 <= temperature_c <= 80:
        raise ValueError("Temperature must be between -40 and 80°C.")

    temp_factor = _temperature_factor(temperature_c)
    effective_power_kw = charger_power_kw * temp_factor

    # Split the charge into a "fast" segment (up to the taper threshold)
    # and a "tapered" segment (above it), since each charges at a
    # different effective rate.
    fast_start = current_soc
    fast_end = min(target_soc, TAPER_THRESHOLD_SOC)
    fast_span = max(0.0, fast_end - fast_start)

    taper_start = max(current_soc, TAPER_THRESHOLD_SOC)
    taper_end = target_soc
    taper_span = max(0.0, taper_end - taper_start)

    energy_fast_kwh = battery_capacity_kwh * (fast_span / 100.0)
    energy_taper_kwh = battery_capacity_kwh * (taper_span / 100.0)
    energy_added_kwh = energy_fast_kwh + energy_taper_kwh

    tapered_power_kw = effective_power_kw * TAPER_POWER_FACTOR

    duration_hours = 0.0
    if energy_fast_kwh > 0:
        duration_hours += energy_fast_kwh / effective_power_kw
    if energy_taper_kwh > 0:
        duration_hours += energy_taper_kwh / tapered_power_kw

    estimated_duration_minutes = duration_hours * 60.0

    # Energy actually drawn is higher than energy added, due to losses.
    energy_required_kwh = energy_added_kwh / CHARGING_EFFICIENCY
    estimated_cost = energy_required_kwh * electricity_price

    assumptions = {
        "charging_efficiency": CHARGING_EFFICIENCY,
        "taper_threshold_soc": TAPER_THRESHOLD_SOC,
        "temperature_factor": round(temp_factor, 3),
        "explanation": (
            "Charging speed is assumed to taper above "
            f"{TAPER_THRESHOLD_SOC:.0f}% SOC to protect the battery, "
            "and is reduced further in cold or very hot conditions. "
            f"A {int((1 - CHARGING_EFFICIENCY) * 100)}% charging-loss "
            "factor is applied when estimating cost."
        ),
    }

    return ChargeEstimate(
        energy_required_kwh=round(energy_required_kwh, 3),
        estimated_duration_minutes=round(estimated_duration_minutes, 2),
        estimated_cost=round(estimated_cost, 2),
        starting_soc=current_soc,
        target_soc=target_soc,
        assumptions=assumptions,
    )

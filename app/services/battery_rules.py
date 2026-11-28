from dataclasses import dataclass


@dataclass
class BatteryInsight:
    level: str
    title: str
    message: str
    recommendation: str


def get_battery_insights(
    current_soc: float,
    temperature_c: float,
    battery_health: float = 100.0,
) -> list[BatteryInsight]:
    """
    Generate practical battery-care insights.

    These are general recommendations, not vehicle-specific diagnostics.
    """

    values = [current_soc, temperature_c, battery_health]

    if not all(isinstance(value, (int, float)) for value in values):
        raise ValueError("Battery inputs must be numeric.")

    if not all(map(lambda value: float("-inf") < value < float("inf"), values)):
        raise ValueError("Battery inputs must be finite numbers.")

    if not 0 <= current_soc <= 100:
        raise ValueError("State of charge must be between 0 and 100.")

    if not -40 <= temperature_c <= 100:
        raise ValueError("Temperature must be between -40 and 100°C.")

    if not 0 <= battery_health <= 100:
        raise ValueError("Battery health must be between 0 and 100.")

    insights = []

    if current_soc < 20:
        insights.append(
            BatteryInsight(
                level="warning",
                title="Low battery level",
                message="Your battery is below 20%.",
                recommendation="Plan a charging stop soon."
            )
        )
    elif current_soc > 90:
        insights.append(
            BatteryInsight(
                level="info",
                title="High state of charge",
                message="Your battery is above 90%.",
                recommendation=(
                    "For everyday use, consider a lower charge limit "
                    "if your vehicle manufacturer recommends one."
                )
            )
        )
    else:
        insights.append(
            BatteryInsight(
                level="good",
                title="Battery charge level",
                message="Your current charge level is within the general 20–90% range.",
                recommendation="Continue monitoring your battery level."
            )
        )

    if temperature_c < 0:
        insights.append(
            BatteryInsight(
                level="warning",
                title="Cold battery conditions",
                message="Low temperatures can reduce charging performance.",
                recommendation=(
                    "Use battery preconditioning if your vehicle supports it."
                )
            )
        )
    elif temperature_c > 45:
        insights.append(
            BatteryInsight(
                level="warning",
                title="High battery temperature",
                message="The reported battery temperature is elevated.",
                recommendation=(
                    "Avoid demanding charging or driving conditions "
                    "and follow your vehicle's temperature warnings."
                )
            )
        )
    elif temperature_c >= 0:
        insights.append(
            BatteryInsight(
                level="good",
                title="Battery temperature",
                message="The reported temperature is not in the general extreme range.",
                recommendation="Continue monitoring temperature during charging."
            )
        )

    if battery_health < 70:
        insights.append(
            BatteryInsight(
                level="warning",
                title="Battery health needs attention",
                message=f"Reported battery health is {battery_health:.1f}%.",
                recommendation="Arrange a battery health check with a qualified service provider."
            )
        )
    elif battery_health < 85:
        insights.append(
            BatteryInsight(
                level="info",
                title="Battery health",
                message=f"Reported battery health is {battery_health:.1f}%.",
                recommendation="Monitor battery health over time."
            )
        )
    else:
        insights.append(
            BatteryInsight(
                level="good",
                title="Battery health",
                message=f"Reported battery health is {battery_health:.1f}%.",
                recommendation="Continue following your vehicle manufacturer's battery-care guidance."
            )
        )

    return insights
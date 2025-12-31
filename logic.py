"""
Recommendation logic for Smart Agriculture Backend.
Contains the engine that analyzes sensor data and returns farming recommendations.

Each function returns a Dictionary with:
  - action: The recommended action (e.g., "Water Now")
  - reasoning: Human-readable explanation of why
"""

from dataclasses import dataclass
from typing import Dict, Any


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------

@dataclass
class SensorReading:
    """Data class representing a sensor reading."""
    soil_moisture: float  # Percentage (0-100)
    temperature: float    # Celsius
    humidity: float       # Percentage (0-100)


@dataclass
class RecommendationResult:
    """Data class representing a recommendation result."""
    action: str
    reason: str
    confidence: float
    details: dict


# ---------------------------------------------------------------------------
# Thresholds & Configuration
# ---------------------------------------------------------------------------

# Default thresholds for irrigation decisions
MOISTURE_CRITICAL_LOW = 30      # Below this → irrigate
MOISTURE_OVERWATER = 80         # Above this → overwatering risk
TEMP_HIGH_STRESS = 35           # Above this → critical irrigation urgency

# Fertilization guard-rails
HUMIDITY_RUNOFF_RISK = 85       # Above this → avoid fertilizing (runoff)
MIN_DAYS_BETWEEN_FERTILIZER = 7 # Minimum days between applications

# Crop-specific thresholds for optimal growing conditions
CROP_THRESHOLDS = {
    "wheat": {
        "moisture_min": 30,
        "moisture_max": 70,
        "temp_min": 15,
        "temp_max": 25,
        "humidity_min": 40,
        "humidity_max": 70,
    },
    "rice": {
        "moisture_min": 60,
        "moisture_max": 90,
        "temp_min": 20,
        "temp_max": 35,
        "humidity_min": 60,
        "humidity_max": 90,
    },
    "corn": {
        "moisture_min": 40,
        "moisture_max": 65,
        "temp_min": 18,
        "temp_max": 32,
        "humidity_min": 50,
        "humidity_max": 80,
    },
    "tomato": {
        "moisture_min": 35,
        "moisture_max": 60,
        "temp_min": 18,
        "temp_max": 29,
        "humidity_min": 50,
        "humidity_max": 70,
    },
    "default": {
        "moisture_min": 30,
        "moisture_max": 70,
        "temp_min": 15,
        "temp_max": 30,
        "humidity_min": 40,
        "humidity_max": 80,
    },
}


# ---------------------------------------------------------------------------
# Mock / Utility Functions
# ---------------------------------------------------------------------------

def get_mock_sensor_reading() -> SensorReading:
    """
    Returns a static mock sensor reading for testing purposes.
    Simulates a scenario where irrigation might be needed.
    """
    return SensorReading(
        soil_moisture=25.0,  # Low moisture - will trigger irrigation
        temperature=28.0,
        humidity=65.0
    )


# ---------------------------------------------------------------------------
# Irrigation Advice (Explainable)
# ---------------------------------------------------------------------------

def get_irrigation_advice(moisture: float, temperature: float) -> Dict[str, Any]:
    """
    Provide irrigation recommendation based on soil moisture and temperature.

    Args:
        moisture: Soil moisture percentage (0-100).
        temperature: Ambient/soil temperature in Celsius.

    Returns:
        Dictionary with keys:
          - action: Recommended action string.
          - reasoning: Human-readable explanation.
    """
    # Rule 1: Overwatering risk (highest priority to warn)
    if moisture > MOISTURE_OVERWATER:
        return {
            "action": "Stop Irrigation - Overwatering Risk",
            "reasoning": (
                f"Soil moisture is at {moisture}%, which exceeds the {MOISTURE_OVERWATER}% "
                "safe threshold. Excess water can cause root rot and nutrient leaching."
            ),
        }

    # Rule 2: Critical irrigation (low moisture + high temp stress)
    if moisture < MOISTURE_CRITICAL_LOW and temperature > TEMP_HIGH_STRESS:
        return {
            "action": "Critical Irrigation Needed",
            "reasoning": (
                f"Soil moisture is critically low ({moisture}%, below {MOISTURE_CRITICAL_LOW}%) "
                f"and temperature is high ({temperature}°C, above {TEMP_HIGH_STRESS}°C). "
                "Plants are under severe water stress; irrigate immediately to prevent wilting."
            ),
        }

    # Rule 3: Standard irrigation needed (low moisture, normal temp)
    if moisture < MOISTURE_CRITICAL_LOW:
        return {
            "action": "Irrigate",
            "reasoning": (
                f"Soil moisture is at {moisture}%, which is below the {MOISTURE_CRITICAL_LOW}% "
                "threshold. Watering is recommended to maintain healthy root-zone moisture."
            ),
        }

    # Rule 4: High temperature but moisture OK - advisory
    if temperature > TEMP_HIGH_STRESS:
        return {
            "action": "Monitor - High Temperature",
            "reasoning": (
                f"Temperature is elevated ({temperature}°C, above {TEMP_HIGH_STRESS}°C) but "
                f"soil moisture ({moisture}%) is adequate. Monitor closely; evapotranspiration "
                "may increase water demand soon."
            ),
        }

    # Rule 5: All good
    return {
        "action": "No Irrigation Needed",
        "reasoning": (
            f"Soil moisture ({moisture}%) and temperature ({temperature}°C) are within "
            "acceptable ranges. No immediate action required."
        ),
    }


# ---------------------------------------------------------------------------
# Fertilization Advice (Explainable)
# ---------------------------------------------------------------------------

def get_fertilization_advice(humidity: float, days_since_last_applied: int) -> Dict[str, Any]:
    """
    Provide fertilization recommendation based on humidity and application history.

    Args:
        humidity: Current air humidity percentage (0-100).
        days_since_last_applied: Days since last fertilizer application.

    Returns:
        Dictionary with keys:
          - action: Recommended action string.
          - reasoning: Human-readable explanation.
    """
    # Rule 1: Avoid fertilizing if humidity is too high (runoff risk)
    if humidity > HUMIDITY_RUNOFF_RISK:
        return {
            "action": "Do Not Fertilize - Runoff Risk",
            "reasoning": (
                f"Humidity is at {humidity}%, exceeding the {HUMIDITY_RUNOFF_RISK}% threshold. "
                "High humidity often correlates with wet conditions or imminent rain, increasing "
                "the risk of fertilizer runoff and environmental contamination. Wait for drier conditions."
            ),
        }

    # Rule 2: Too soon since last application
    if days_since_last_applied < MIN_DAYS_BETWEEN_FERTILIZER:
        days_remaining = MIN_DAYS_BETWEEN_FERTILIZER - days_since_last_applied
        return {
            "action": "Do Not Fertilize - Too Recent",
            "reasoning": (
                f"Only {days_since_last_applied} day(s) have passed since the last fertilizer "
                f"application. Wait at least {days_remaining} more day(s) to avoid over-fertilization, "
                "which can cause nutrient burn and groundwater pollution."
            ),
        }

    # Rule 3: Conditions are suitable for fertilization
    return {
        "action": "Fertilize",
        "reasoning": (
            f"Humidity ({humidity}%) is within safe limits and it has been {days_since_last_applied} "
            f"day(s) since the last application (minimum interval: {MIN_DAYS_BETWEEN_FERTILIZER} days). "
            "Conditions are suitable for fertilizer application."
        ),
    }


# ---------------------------------------------------------------------------
# Combined / Crop-Specific Recommendation (legacy + enhanced)
# ---------------------------------------------------------------------------

def get_recommendation(
    sensor_data: SensorReading,
    crop_type: str
) -> RecommendationResult:
    """
    Analyze sensor data and generate farming recommendations for a specific crop.

    Args:
        sensor_data: Current sensor readings.
        crop_type: Type of crop being grown.

    Returns:
        RecommendationResult with action, reason, confidence, and details.
    """
    # Get thresholds for the crop, fallback to default
    thresholds = CROP_THRESHOLDS.get(crop_type.lower(), CROP_THRESHOLDS["default"])

    issues: list[str] = []
    actions: list[str] = []

    # --- Check soil moisture ---
    if sensor_data.soil_moisture < thresholds["moisture_min"]:
        issues.append(
            f"Soil moisture ({sensor_data.soil_moisture}%) is below optimal "
            f"({thresholds['moisture_min']}%)"
        )
        actions.append("Irrigate")
    elif sensor_data.soil_moisture > thresholds["moisture_max"]:
        issues.append(
            f"Soil moisture ({sensor_data.soil_moisture}%) is above optimal "
            f"({thresholds['moisture_max']}%)"
        )
        actions.append("Reduce watering / Improve drainage")

    # --- Check temperature ---
    if sensor_data.temperature < thresholds["temp_min"]:
        issues.append(
            f"Temperature ({sensor_data.temperature}°C) is below optimal "
            f"({thresholds['temp_min']}°C)"
        )
        actions.append("Consider protective covering")
    elif sensor_data.temperature > thresholds["temp_max"]:
        issues.append(
            f"Temperature ({sensor_data.temperature}°C) is above optimal "
            f"({thresholds['temp_max']}°C)"
        )
        actions.append("Provide shade / Increase irrigation")

    # --- Check humidity ---
    if sensor_data.humidity < thresholds["humidity_min"]:
        issues.append(
            f"Humidity ({sensor_data.humidity}%) is below optimal "
            f"({thresholds['humidity_min']}%)"
        )
        actions.append("Consider misting")
    elif sensor_data.humidity > thresholds["humidity_max"]:
        issues.append(
            f"Humidity ({sensor_data.humidity}%) is above optimal "
            f"({thresholds['humidity_max']}%)"
        )
        actions.append("Improve ventilation")

    # --- Generate final recommendation ---
    if not issues:
        return RecommendationResult(
            action="No action needed",
            reason="All sensor readings are within optimal range",
            confidence=1.0,
            details={
                "crop_type": crop_type,
                "status": "optimal",
                "current_readings": {
                    "soil_moisture": sensor_data.soil_moisture,
                    "temperature": sensor_data.temperature,
                    "humidity": sensor_data.humidity,
                },
                "thresholds": thresholds,
            },
        )

    # Calculate confidence based on number of issues
    confidence = max(0.7, 1.0 - (len(issues) * 0.1))

    return RecommendationResult(
        action=" + ".join(actions),
        reason="; ".join(issues),
        confidence=confidence,
        details={
            "crop_type": crop_type,
            "status": "needs_attention",
            "issues_found": len(issues),
            "current_readings": {
                "soil_moisture": sensor_data.soil_moisture,
                "temperature": sensor_data.temperature,
                "humidity": sensor_data.humidity,
            },
            "thresholds": thresholds,
        },
    )

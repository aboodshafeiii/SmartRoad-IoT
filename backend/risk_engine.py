
"""
SmartRoad AIoT - Central Risk Engine
Author: Abd Alkareem Shafie

Centralized rule-based risk assessment using
AI camera and environmental road telemetry.
"""

from datetime import datetime, timezone

from backend.config import CAMERA_ID, ROAD_NODE_ID

from backend.repository import (
    get_latest_camera,
    get_latest_road,
    save_risk_event,
)


RISK_ORDER = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 2,
    "CRITICAL": 3,
}

MAX_DATA_AGE_SECONDS = 30

_last_signature = None


def is_fresh(document):

    if not document:
        return False

    received_at = document.get("received_at")

    if not isinstance(received_at, datetime):
        return False

    if received_at.tzinfo is None:
        received_at = received_at.replace(
            tzinfo=timezone.utc
        )

    age = (
        datetime.now(timezone.utc) - received_at
    ).total_seconds()

    return 0 <= age <= MAX_DATA_AGE_SECONDS


def evaluate_risk():

    camera = get_latest_camera(CAMERA_ID)
    road = get_latest_road(ROAD_NODE_ID)

    camera_available = is_fresh(camera)
    road_available = is_fresh(road)

    level = "LOW"
    reasons = []

    vehicle_count = None
    pedestrian_count = None

    def escalate(new_level, reason):

        nonlocal level

        if RISK_ORDER[new_level] > RISK_ORDER[level]:
            level = new_level

        if reason not in reasons:
            reasons.append(reason)

    # Environmental and road conditions

    if road_available:

        analysis = road.get("analysis", {})
        sensors = road.get("sensors", {})

        road_level = analysis.get("risk_level", "LOW")

        if road_level in RISK_ORDER:
            level = road_level

        if analysis.get("obstacle_detected"):
            escalate("HIGH", "Road obstacle detected")

        distance = sensors.get("distance_cm")

        if (
            analysis.get("distance_sensor_valid")
            and distance is not None
            and distance <= 15
        ):
            escalate("CRITICAL", "Very close road obstacle")

        if analysis.get("fog_simulated"):
            escalate("HIGH", "Reduced road visibility")

        if analysis.get("slip_risk_estimated"):
            escalate("MODERATE", "Estimated slippery road")

        if analysis.get("darkness_detected"):
            escalate("MODERATE", "Low environmental light")

        if not analysis.get("weather_sensor_valid"):
            escalate("MODERATE", "Invalid weather readings")

        if not analysis.get("distance_sensor_valid"):
            escalate("MODERATE", "Invalid distance reading")

    # AI camera analysis

    if camera_available:

        vehicle_count = camera.get("vehicle_count", 0)
        pedestrian_count = camera.get("pedestrian_count", 0)

        if vehicle_count >= 20:
            escalate("HIGH", "Heavy traffic density")

        elif vehicle_count >= 10:
            escalate("MODERATE", "Increased traffic density")

    # Combined camera and environmental conditions

    if camera_available and road_available:

        analysis = road.get("analysis", {})

        if (
            pedestrian_count > 0
            and analysis.get("fog_simulated")
        ):
            escalate(
                "CRITICAL",
                "Pedestrians present during poor visibility",
            )

        if (
            pedestrian_count > 0
            and analysis.get("obstacle_detected")
        ):
            escalate(
                "CRITICAL",
                "Pedestrians and road obstacle detected",
            )

        if (
            vehicle_count >= 10
            and analysis.get("slip_risk_estimated")
        ):
            escalate(
                "HIGH",
                "Traffic combined with slippery road conditions",
            )

    # Data availability

    if not camera_available:
        reasons.append("Camera telemetry unavailable or stale")

    if not road_available:
        reasons.append("Road telemetry unavailable or stale")

    if not camera_available and not road_available:
        level = "UNKNOWN"

    elif not reasons:
        reasons.append(
            "Normal conditions"
            if level == "LOW"
            else "Road node reported " + level
        )

    return {
        "schema_version": "1.0",
        "risk_level": level,
        "reasons": reasons,
        "camera_id": CAMERA_ID,
        "road_node_id": ROAD_NODE_ID,
        "camera_available": camera_available,
        "road_available": road_available,
        "data_complete": camera_available and road_available,
        "vehicle_count": vehicle_count,
        "pedestrian_count": pedestrian_count,
        "evaluated_at": datetime.now(timezone.utc),
    }


def process_risk():

    global _last_signature

    result = evaluate_risk()

    signature = (
        result["risk_level"],
        result["camera_available"],
        result["road_available"],
        tuple(sorted(result["reasons"])),
    )

    if signature != _last_signature:

        event_id = save_risk_event(result)

        _last_signature = signature

        result["event_id"] = event_id
        result["new_event"] = True

    else:
        result["new_event"] = False

    return result


"""
SmartRoad AIoT - Database Repository
Author: Abd Alkareem Shafie
"""

from datetime import datetime, timezone

from pymongo import DESCENDING

from backend.database import (
    camera_telemetry,
    road_telemetry,
    device_status,
    risk_events,
    command_ack,
)

from backend.schemas import (
    CameraTelemetry,
    RoadTelemetry,
    DeviceStatus,
    CommandAcknowledgment,
)


def utc_now():
    return datetime.now(timezone.utc)


def save_camera_telemetry(payload: dict):
    document = CameraTelemetry.model_validate(
        payload
    ).model_dump(mode="python")

    document["received_at"] = utc_now()

    result = camera_telemetry.insert_one(document)

    return str(result.inserted_id)


def save_road_telemetry(payload: dict):
    document = RoadTelemetry.model_validate(
        payload
    ).model_dump(mode="python")

    document["received_at"] = utc_now()

    result = road_telemetry.insert_one(document)

    return str(result.inserted_id)


def update_device_status(payload: dict):
    document = DeviceStatus.model_validate(
        payload
    ).model_dump(mode="python")

    document["updated_at"] = utc_now()

    device_status.update_one(
        {"device_id": document["device_id"]},
        {"$set": document},
        upsert=True,
    )


def save_risk_event(payload: dict):
    document = dict(payload)
    document["received_at"] = utc_now()

    result = risk_events.insert_one(document)

    return str(result.inserted_id)


def save_command_ack(payload: dict):
    document = CommandAcknowledgment.model_validate(
        payload
    ).model_dump(mode="python")

    document["received_at"] = utc_now()

    result = command_ack.insert_one(document)

    return str(result.inserted_id)


def get_latest_camera(device_id="CAM-01"):
    return camera_telemetry.find_one(
        {"device_id": device_id},
        {"_id": 0},
        sort=[("received_at", DESCENDING)],
    )


def get_latest_road(device_id="ROAD-01"):
    return road_telemetry.find_one(
        {"device_id": device_id},
        {"_id": 0},
        sort=[("received_at", DESCENDING)],
    )


def get_recent_camera(device_id="CAM-01", limit=100):
    return list(
        camera_telemetry.find(
            {"device_id": device_id},
            {"_id": 0},
        )
        .sort("received_at", DESCENDING)
        .limit(limit)
    )


def get_recent_road(device_id="ROAD-01", limit=100):
    return list(
        road_telemetry.find(
            {"device_id": device_id},
            {"_id": 0},
        )
        .sort("received_at", DESCENDING)
        .limit(limit)
    )


def get_recent_risk_events(limit=100):
    return list(
        risk_events.find({}, {"_id": 0})
        .sort("received_at", DESCENDING)
        .limit(limit)
    )


def get_device_statuses():
    return list(
        device_status.find({}, {"_id": 0})
    )


def get_recent_command_ack(limit=50):
    return list(
        command_ack.find({}, {"_id": 0})
        .sort("received_at", DESCENDING)
        .limit(limit)
    )

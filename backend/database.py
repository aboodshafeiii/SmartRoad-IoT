"""
SmartRoad AIoT - Database Connection
Author: Abd Alkareem Shafie
"""

import logging

from pymongo import MongoClient, DESCENDING

from backend.config import (
    MONGODB_URI,
    MONGODB_DATABASE,
)

logger = logging.getLogger(__name__)


client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000,
    connectTimeoutMS=10000,
    socketTimeoutMS=10000,
)

db = client[MONGODB_DATABASE]


camera_telemetry = db["camera_telemetry"]
road_telemetry = db["road_telemetry"]
device_status = db["device_status"]
risk_events = db["risk_events"]
command_ack = db["command_ack"]


def initialize_database():

    client.admin.command("ping")

    camera_telemetry.create_index([
        ("device_id", 1),
        ("received_at", DESCENDING),
    ])

    road_telemetry.create_index([
        ("device_id", 1),
        ("received_at", DESCENDING),
    ])

    risk_events.create_index([
        ("received_at", DESCENDING),
    ])

    device_status.create_index(
        "device_id",
        unique=True,
    )

    command_ack.create_index([
        ("received_at", DESCENDING),
    ])

    logger.info("MongoDB initialized successfully")


def close_database():
    client.close()
    logger.info("MongoDB connection closed")
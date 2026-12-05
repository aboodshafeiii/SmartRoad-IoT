"""
SmartRoad AIoT - Backend Configuration
Author: Abd Alkareem Shafie
"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()

    if not value:
        raise ValueError(
            f"Missing environment variable: {name}"
        )

    return value


MONGODB_URI = required_env("MONGODB_URI")

MONGODB_DATABASE = os.getenv(
    "MONGODB_DATABASE",
    "smartroad_aiot"
)

CAMERA_ID = os.getenv("CAMERA_ID", "CAM-01")
ROAD_NODE_ID = os.getenv("ROAD_NODE_ID", "ROAD-01")

BACKEND_CLIENT_ID = "smartroad-backend-service"

API_HOST = "127.0.0.1"
API_PORT = 8000
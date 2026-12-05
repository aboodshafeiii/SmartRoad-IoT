"""
SmartRoad AIoT - Dashboard API Client
Author: Abd Alkareem Shafie
"""

import os
import requests


BASE_URL = os.getenv(
    "SMARTROAD_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


class APIError(Exception):
    pass


def get_data(endpoint, params=None):
    try:
        response = requests.get(
            f"{BASE_URL}{endpoint}",
            params=params,
            timeout=10,
        )

        response.raise_for_status()
        return response.json()

    except (requests.RequestException, ValueError) as exc:
        raise APIError(
            "Unable to retrieve data from SmartRoad API"
        ) from exc


def get_health():
    return get_data("/api/health")


def get_overview():
    return get_data("/api/overview")


def get_latest_camera():
    return get_data("/api/camera/latest")


def get_latest_road():
    return get_data("/api/road/latest")


def get_camera_history(limit=100):
    return get_data(
        "/api/camera/history",
        {"limit": limit},
    )


def get_road_history(limit=100):
    return get_data(
        "/api/road/history",
        {"limit": limit},
    )


def get_risk_history(limit=100):
    return get_data(
        "/api/risk/history",
        {"limit": limit},
    )


def get_devices():
    return get_data("/api/devices")


def get_command_history(limit=50):
    return get_data(
        "/api/commands/history",
        {"limit": limit},
    )
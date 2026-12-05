"""
SmartRoad AIoT - REST API
Author: Abd Alkareem Shafie
"""

from fastapi import FastAPI, Query

from backend.database import client

from backend.config import CAMERA_ID, ROAD_NODE_ID

from backend.repository import (
    get_latest_camera,
    get_latest_road,
    get_recent_camera,
    get_recent_road,
    get_recent_risk_events,
    get_device_statuses,
    get_recent_command_ack,
)


app = FastAPI(
    title="SmartRoad AIoT API",
    description="Intelligent Road Monitoring System",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "project": "SmartRoad AIoT",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/api/health")
def health():
    client.admin.command("ping")

    return {
        "api": "online",
        "database": "connected",
    }


@app.get("/api/camera/latest")
def latest_camera():
    return get_latest_camera(CAMERA_ID)


@app.get("/api/road/latest")
def latest_road():
    return get_latest_road(ROAD_NODE_ID)


@app.get("/api/camera/history")
def camera_history(
    limit: int = Query(100, ge=1, le=1000)
):
    return get_recent_camera(CAMERA_ID, limit)


@app.get("/api/road/history")
def road_history(
    limit: int = Query(100, ge=1, le=1000)
):
    return get_recent_road(ROAD_NODE_ID, limit)


@app.get("/api/risk/latest")
def latest_risk():
    events = get_recent_risk_events(limit=1)

    return events[0] if events else None


@app.get("/api/risk/history")
def risk_history(
    limit: int = Query(100, ge=1, le=1000)
):
    return get_recent_risk_events(limit)


@app.get("/api/devices")
def devices():
    return get_device_statuses()


@app.get("/api/commands/history")
def command_history(
    limit: int = Query(50, ge=1, le=500)
):
    return get_recent_command_ack(limit)


@app.get("/api/overview")
def overview():
    events = get_recent_risk_events(limit=1)

    return {
        "camera": get_latest_camera(CAMERA_ID),
        "road": get_latest_road(ROAD_NODE_ID),
        "risk": events[0] if events else None,
        "devices": get_device_statuses(),
    }
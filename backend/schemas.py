
"""
SmartRoad AIoT - Data Validation Schemas
Author: Abd Alkareem Shafie
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SmartRoadSchema(BaseModel):
    model_config = ConfigDict(extra="allow")


class CameraTelemetry(SmartRoadSchema):
    schema_version: str = "1.0"
    device_id: str
    device_type: Literal["ai_camera"] = "ai_camera"
    timestamp: datetime | None = None
    frame_number: int = Field(ge=0)
    video_time_seconds: float = Field(ge=0)
    vehicle_count: int = Field(ge=0)
    pedestrian_count: int = Field(ge=0)
    total_objects: int = Field(ge=0)
    class_counts: dict[str, int] = Field(default_factory=dict)
    size_counts: dict[str, int] = Field(default_factory=dict)
    status: str = "online"
    message_id: str | None = None
    session_id: str | None = None
    source_type: str | None = None
    source: str | None = None


class RoadSensors(SmartRoadSchema):
    temperature_c: float | None = None
    humidity_percent: float | None = Field(
        default=None, ge=0, le=100
    )
    distance_cm: float | None = Field(default=None, ge=0)
    light_raw: int = Field(ge=0)
    rain_percent: float = Field(ge=0, le=100)
    visibility_percent: float = Field(ge=0, le=100)


class RoadAnalysis(SmartRoadSchema):
    risk_level: Literal["LOW", "MODERATE", "HIGH", "CRITICAL"]
    obstacle_detected: bool
    darkness_detected: bool
    fog_simulated: bool
    slip_risk_estimated: bool
    weather_sensor_valid: bool
    distance_sensor_valid: bool


class RoadActuators(SmartRoadSchema):
    streetlight: bool
    warning_light: str


class RoadTelemetry(SmartRoadSchema):
    schema_version: str = "1.0"
    device_id: str
    device_type: Literal["road_node"] = "road_node"
    uptime_ms: int = Field(ge=0)
    source_type: str = "wokwi_simulation"
    sensors: RoadSensors
    analysis: RoadAnalysis
    actuators: RoadActuators
    status: str = "online"
    mqtt_connected: bool


class DeviceStatus(SmartRoadSchema):
    device_id: str
    status: Literal["online", "offline"]


class CommandAcknowledgment(SmartRoadSchema):
    device_id: str | None = None
    command_id: str | None = None
    action: str | None = None
    status: str

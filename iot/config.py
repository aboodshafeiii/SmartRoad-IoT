"""
SmartRoad AIoT - MQTT Configuration
Author: Abd Alkareem Shafie

Centralized configuration and secure credential loading.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()

    if not value:
        raise ValueError(
            f"Missing required environment variable: {name}"
        )

    return value


@dataclass(frozen=True, slots=True)
class MQTTConfig:
    host: str
    port: int
    keepalive: int
    ca_cert: Path
    username: str
    password: str = field(repr=False)


def load_mqtt_config(role: str) -> MQTTConfig:
    role = role.upper()

    if role not in {"CAMERA", "ESP32", "BACKEND"}:
        raise ValueError(
            f"Unsupported MQTT role: {role}"
        )

    host = required_env("MQTT_HOST")
    port = int(os.getenv("MQTT_PORT", "8883"))
    keepalive = int(os.getenv("MQTT_KEEPALIVE", "60"))

    if not 1 <= port <= 65535:
        raise ValueError("Invalid MQTT port")

    if keepalive <= 0:
        raise ValueError("Invalid MQTT keepalive")

    ca_cert = ROOT / os.getenv(
        "MQTT_CA_CERT",
        "iot/certs/emqxsl-ca.crt"
    )

    if not ca_cert.is_file():
        raise FileNotFoundError(
            f"CA certificate not found: {ca_cert}"
        )

    return MQTTConfig(
        host=host,
        port=port,
        keepalive=keepalive,
        ca_cert=ca_cert,
        username=required_env(
            f"MQTT_{role}_USERNAME"
        ),
        password=required_env(
            f"MQTT_{role}_PASSWORD"
        ),
    )


CAMERA_ID = os.getenv("CAMERA_ID", "CAM-01")
ROAD_NODE_ID = os.getenv("ROAD_NODE_ID", "ROAD-01")

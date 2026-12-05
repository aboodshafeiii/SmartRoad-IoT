"""
SmartRoad AIoT - MQTT Topics
Author: Abd Alkareem Shafie

Centralized MQTT topic definitions.
"""


def camera_topics(camera_id: str) -> dict[str, str]:
    base = f"smartroad/cameras/{camera_id}"

    return {
        "telemetry": f"{base}/telemetry",
        "status": f"{base}/status",
    }


def road_node_topics(node_id: str) -> dict[str, str]:
    base = f"smartroad/nodes/{node_id}"

    return {
        "telemetry": f"{base}/telemetry",
        "status": f"{base}/status",
        "commands": f"{base}/commands",
        "ack": f"{base}/ack",
    }

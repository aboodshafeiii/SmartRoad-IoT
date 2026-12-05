
"""
SmartRoad AIoT - Traffic Analytics and Telemetry
Author: Abd Alkareem Shafie
Student ID: 12241203

Converts tracked objects into structured IoT telemetry.
"""

from collections import Counter
from datetime import datetime, timezone

from edge.classifier import classify_vehicle_size
from edge.tracker import CLASS_NAMES


def analyze_traffic(
    tracks,
    camera_id="CAM-01",
    frame_number=0,
    video_time_seconds=0.0,
):

    class_counts = Counter(
        obj.label for obj in tracks
    )

    size_counts = Counter(
        size
        for obj in tracks
        if (
            size := classify_vehicle_size(obj.label)
        ) is not None
    )

    vehicle_count = sum(size_counts.values())
    pedestrian_count = class_counts["human"]

    return {
        "schema_version": "1.0",
        "device_id": camera_id,
        "device_type": "ai_camera",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "frame_number": frame_number,
        "video_time_seconds": round(
            video_time_seconds, 2
        ),
        "vehicle_count": vehicle_count,
        "pedestrian_count": pedestrian_count,
        "total_objects": len(tracks),
        "class_counts": {
            label: class_counts[label]
            for label in CLASS_NAMES
        },
        "size_counts": {
            size: size_counts[size]
            for size in ("small", "medium", "large")
        },
        "status": "online",
    }

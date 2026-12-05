
"""
SmartRoad AIoT - Vehicle Size Classification
Author: Abd Alkareem Shafie
Student ID: 12241203

Semantic vehicle size categories.
"""


VEHICLE_SIZE_MAP = {
    "bicycle": "small",
    "motorcycle": "small",
    "car": "medium",
    "truck": "large",
    "bus": "large",
}


def classify_vehicle_size(label: str) -> str | None:

    return VEHICLE_SIZE_MAP.get(
        label.strip().lower()
    )

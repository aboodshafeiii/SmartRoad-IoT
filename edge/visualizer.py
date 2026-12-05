
"""
SmartRoad AIoT - Detection and Tracking Visualization
Author: Abd Alkareem Shafie
Student ID: 12241203
"""

import cv2

from edge.classifier import classify_vehicle_size


COLORS = {
    "car": (255, 170, 0),
    "motorcycle": (0, 200, 255),
    "truck": (255, 0, 180),
    "bus": (0, 220, 0),
    "human": (0, 80, 255),
    "bicycle": (220, 220, 0),
}


def draw_detections(frame, detections):

    output = frame.copy()
    height, width = output.shape[:2]

    scale = max(
        0.4,
        min(0.65, width / 1600),
    )

    for detection in detections:

        x1, y1, x2, y2 = map(
            int, detection.bbox
        )

        x1 = max(0, min(x1, width - 1))
        x2 = max(0, min(x2, width - 1))
        y1 = max(0, min(y1, height - 1))
        y2 = max(0, min(y2, height - 1))

        color = COLORS.get(
            detection.label,
            (255, 255, 255),
        )

        size = classify_vehicle_size(
            detection.label
        )

        track_id = getattr(
            detection, "track_id", None
        )

        label = detection.label.upper()

        if track_id is not None:
            label = f"#{track_id} {label}"

        if size:
            label += f" | {size.upper()}"

        label += f" {detection.confidence:.0%}"

        cv2.rectangle(
            output,
            (x1, y1),
            (x2, y2),
            color,
            2,
        )

        (tw, th), baseline = cv2.getTextSize(
            label,
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            1,
        )

        tx = max(
            0, min(x1, width - tw - 8)
        )

        ty = max(th + 6, y1 - 5)

        cv2.rectangle(
            output,
            (tx, ty - th - 5),
            (
                min(tx + tw + 8, width - 1),
                min(ty + baseline + 2, height - 1),
            ),
            color,
            -1,
        )

        cv2.putText(
            output,
            label,
            (tx + 4, ty),
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    return output


def draw_summary(frame, vehicles, pedestrians):

    output = frame.copy()

    cv2.rectangle(
        output,
        (0, 0),
        (output.shape[1], 76),
        (25, 25, 25),
        -1,
    )

    cv2.putText(
        output,
        "SMARTROAD AIoT",
        (15, 27),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    summary = (
        f"Vehicles: {vehicles} | "
        f"Pedestrians: {pedestrians}"
    )

    cv2.putText(
        output,
        summary,
        (15, 57),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (80, 230, 150),
        1,
        cv2.LINE_AA,
    )

    return output

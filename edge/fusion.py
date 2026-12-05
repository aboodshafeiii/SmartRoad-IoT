
"""
SmartRoad AIoT - Intelligent Traffic Monitoring System
Author: Abd Alkareem Shafie
Student ID: 12241203

Cross-model detection fusion and duplicate suppression.
"""

from collections.abc import Sequence

from edge.detector import Detection


VEHICLE_CLASSES = {
    "car",
    "motorcycle",
    "truck",
    "bus",
    "bicycle",
}


def calculate_iou(box_a, box_b):

    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])

    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])

    intersection = (
        max(0.0, x2 - x1)
        * max(0.0, y2 - y1)
    )

    area_a = (
        max(0.0, box_a[2] - box_a[0])
        * max(0.0, box_a[3] - box_a[1])
    )

    area_b = (
        max(0.0, box_b[2] - box_b[0])
        * max(0.0, box_b[3] - box_b[1])
    )

    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0.0


def are_duplicates(first, second, iou_threshold):

    if first.source == second.source:
        return False

    overlap = calculate_iou(
        first.bbox,
        second.bbox,
    )

    if first.label == second.label:
        return overlap >= iou_threshold

    if (
        first.label in VEHICLE_CLASSES
        and second.label in VEHICLE_CLASSES
    ):
        return overlap >= 0.75

    return False


def fuse_detections(
    custom: Sequence[Detection],
    general: Sequence[Detection],
    iou_threshold: float = 0.50,
) -> list[Detection]:

    if not 0 < iou_threshold <= 1:
        raise ValueError("Invalid IoU threshold")

    candidates = sorted(
        [*custom, *general],
        key=lambda detection: detection.confidence,
        reverse=True,
    )

    fused = []

    for candidate in candidates:

        duplicate = any(
            are_duplicates(
                candidate,
                existing,
                iou_threshold,
            )
            for existing in fused
        )

        if not duplicate:
            fused.append(candidate)

    return fused


"""
SmartRoad AIoT - Detection Engine Tests
Author: Abd Alkareem Shafie
Student ID: 12241203
"""

import pytest

from edge.detector import Detection
from edge.fusion import calculate_iou, fuse_detections
from edge.classifier import classify_vehicle_size


def test_identical_boxes():
    box = (0, 0, 100, 100)

    assert calculate_iou(box, box) == 1.0


def test_non_overlapping_boxes():
    first = (0, 0, 100, 100)
    second = (200, 200, 300, 300)

    assert calculate_iou(first, second) == 0.0


def test_partial_overlap():
    first = (0, 0, 100, 100)
    second = (50, 0, 150, 100)

    assert calculate_iou(
        first, second
    ) == pytest.approx(1 / 3)


def test_empty_detections():
    assert fuse_detections([], []) == []


def test_duplicate_vehicle_removed():
    custom = Detection(
        (0, 0, 100, 100),
        "car",
        0.95,
        "custom",
    )

    general = Detection(
        (2, 2, 102, 102),
        "car",
        0.80,
        "general",
    )

    result = fuse_detections(
        [custom], [general]
    )

    assert result == [custom]


def test_separate_vehicles_preserved():
    custom = Detection(
        (0, 0, 100, 100),
        "car",
        0.95,
        "custom",
    )

    general = Detection(
        (200, 200, 300, 300),
        "car",
        0.90,
        "general",
    )

    result = fuse_detections(
        [custom], [general]
    )

    assert len(result) == 2


def test_human_and_vehicle_preserved():
    vehicle = Detection(
        (0, 0, 100, 100),
        "motorcycle",
        0.90,
        "custom",
    )

    human = Detection(
        (0, 0, 100, 100),
        "human",
        0.85,
        "general",
    )

    result = fuse_detections(
        [vehicle], [human]
    )

    assert len(result) == 2


def test_conflicting_vehicle_labels():
    custom = Detection(
        (0, 0, 100, 100),
        "truck",
        0.80,
        "custom",
    )

    general = Detection(
        (0, 0, 100, 100),
        "bus",
        0.92,
        "general",
    )

    result = fuse_detections(
        [custom], [general]
    )

    assert result == [general]


def test_invalid_threshold():
    with pytest.raises(ValueError):
        fuse_detections([], [], 1.5)


@pytest.mark.parametrize(
    "label, expected",
    [
        ("bicycle", "small"),
        ("motorcycle", "small"),
        ("car", "medium"),
        ("truck", "large"),
        ("bus", "large"),
        ("human", None),
        ("unknown", None),
    ],
)
def test_vehicle_size(label, expected):
    assert classify_vehicle_size(label) == expected

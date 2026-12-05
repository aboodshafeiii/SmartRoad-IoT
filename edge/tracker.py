
"""
SmartRoad AIoT - Intelligent Traffic Monitoring System
Author: Abd Alkareem Shafie
Student ID: 12241203

Multi-object tracking using ByteTrack.
"""

from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np

from ultralytics.engine.results import Boxes
from ultralytics.trackers.byte_tracker import BYTETracker

from edge.detector import Detection


CLASS_NAMES = (
    "human",
    "bicycle",
    "car",
    "motorcycle",
    "bus",
    "truck",
)

CLASS_IDS = {
    label: index
    for index, label in enumerate(CLASS_NAMES)
}


@dataclass(frozen=True)
class TrackedObject:
    track_id: int
    bbox: tuple[float, float, float, float]
    label: str
    confidence: float


class TrafficTracker:

    def __init__(self):

        config = SimpleNamespace(
            track_high_thresh=0.35,
            track_low_thresh=0.10,
            new_track_thresh=0.35,
            track_buffer=30,
            match_thresh=0.80,
            fuse_score=True,
        )

        self.tracker = BYTETracker(config)

    def update(
        self,
        detections: list[Detection],
        frame: np.ndarray,
    ) -> list[TrackedObject]:

        rows = [
            [
                *detection.bbox,
                detection.confidence,
                CLASS_IDS[detection.label],
            ]
            for detection in detections
            if detection.label in CLASS_IDS
        ]

        data = np.asarray(
            rows,
            dtype=np.float32,
        ).reshape(-1, 6)

        boxes = Boxes(
            data,
            orig_shape=frame.shape[:2],
        )

        tracks = self.tracker.update(
            boxes,
            frame,
        )

        tracked_objects = []

        for track in tracks:

            x1, y1, x2, y2 = track[:4]

            track_id = int(track[4])
            confidence = float(track[5])
            class_id = int(track[6])

            tracked_objects.append(
                TrackedObject(
                    track_id=track_id,
                    bbox=(
                        float(x1),
                        float(y1),
                        float(x2),
                        float(y2),
                    ),
                    label=CLASS_NAMES[class_id],
                    confidence=confidence,
                )
            )

        return tracked_objects

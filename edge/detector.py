
"""
SmartRoad AIoT - Intelligent Traffic Monitoring System
Author: Abd Alkareem Shafie
Student ID: 12241203

Dual-model object detection engine.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Detection:
    bbox: tuple[float, float, float, float]
    label: str
    confidence: float
    source: str


class TrafficDetector:

    CUSTOM_CLASSES = {"car", "motorcycle", "truck"}

    GENERAL_CLASSES = {
        "person",
        "bicycle",
        "car",
        "motorcycle",
        "bus",
        "truck",
    }

    def __init__(self, confidence=0.35, image_size=640):
        self.confidence = confidence
        self.image_size = image_size

        self.custom_model = YOLO(
            str(ROOT / "models" / "best.pt")
        )

        self.general_model = YOLO(
            str(ROOT / "models" / "yolo11n.pt")
        )

    def _predict(self, model, frame, allowed_classes, source):

        results = model.predict(
            source=frame,
            conf=self.confidence,
            imgsz=self.image_size,
            verbose=False,
        )

        detections = []

        for result in results:
            for box in result.boxes:

                class_id = int(box.cls.item())
                label = str(result.names[class_id]).lower()

                if label not in allowed_classes:
                    continue

                if label == "person":
                    label = "human"

                bbox = tuple(
                    float(value)
                    for value in box.xyxy[0].tolist()
                )

                detections.append(
                    Detection(
                        bbox=bbox,
                        label=label,
                        confidence=float(box.conf.item()),
                        source=source,
                    )
                )

        return detections

    def detect(self, frame: np.ndarray):

        if frame is None or frame.size == 0:
            raise ValueError("Invalid input frame")

        custom = self._predict(
            self.custom_model,
            frame,
            self.CUSTOM_CLASSES,
            "custom",
        )

        general = self._predict(
            self.general_model,
            frame,
            self.GENERAL_CLASSES,
            "general",
        )

        return custom, general

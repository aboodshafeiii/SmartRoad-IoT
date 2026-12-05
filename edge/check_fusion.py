
"""
SmartRoad AIoT - Detection Fusion Smoke Test
Author: Abd Alkareem Shafie
Student ID: 12241203
"""

from collections import Counter
from pathlib import Path

import cv2

from edge.detector import TrafficDetector
from edge.fusion import fuse_detections
from edge.visualizer import draw_detections
from edge.classifier import classify_vehicle_size


ROOT = Path(__file__).resolve().parents[1]


def main():

    image_path = ROOT / "samples" / "traffic.jpg"
    output_dir = ROOT / "data"

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    frame = cv2.imread(str(image_path))

    if frame is None:
        raise FileNotFoundError(image_path)

    detector = TrafficDetector()

    custom, general = detector.detect(frame)

    fused = fuse_detections(custom, general)

    class_counts = Counter(
        detection.label
        for detection in fused
    )

    size_counts = Counter(
        size
        for detection in fused
        if (size := classify_vehicle_size(
            detection.label
        )) is not None
    )

    print("\nDETECTION FUSION RESULTS")
    print("-" * 45)

    print(f"Custom detections: {len(custom)}")
    print(f"General detections: {len(general)}")
    print(f"Before fusion: {len(custom) + len(general)}")
    print(f"After fusion: {len(fused)}")

    removed = len(custom) + len(general) - len(fused)

    print(f"Suppressed duplicates: {removed}")

    print("\nOBJECT CLASS COUNTS")

    for label, count in sorted(class_counts.items()):
        print(f"{label}: {count}")

    print("\nVEHICLE SIZE COUNTS")

    for size in ("small", "medium", "large"):
        print(f"{size}: {size_counts[size]}")

    print(f"\nPedestrians: {class_counts['human']}")

    print(f"Vehicles: {sum(size_counts.values())}")

    images = {
        "custom_detections.jpg": custom,
        "general_detections.jpg": general,
        "fused_detections.jpg": fused,
    }

    for filename, detections in images.items():

        output = draw_detections(
            frame,
            detections,
        )

        output_path = output_dir / filename

        if not cv2.imwrite(str(output_path), output):
            raise IOError(
                f"Could not save {output_path}"
            )

        print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
